"""Connected opposite-layer reference backing and explicit crossover exceptions."""
import math
from shapely.geometry import box, LineString
from shapely.ops import unary_union, linemerge
from copper_graph import GeometryUnavailable
from sensitive_geometry import positive_number, route_centerline

VERSION = 'connected-reference-backing-v2'


def reference_metrics(graph, objects, policy):
    if policy.get('version') != VERSION:
        raise ValueError('Unsupported reference-backing policy')
    tolerance = positive_number(policy.get('arc_chord_tolerance_mm'), 'reference arc tolerance')
    if tolerance > .01:
        raise ValueError('Reference arc tolerance cannot exceed 0.01 mm')
    layer_map = policy.get('reference_layers')
    if not isinstance(layer_map, dict) or not layer_map:
        raise ValueError('Reference layer mapping must be explicit')
    for layer, reference in layer_map.items():
        if layer not in graph.data['layers'] or reference not in graph.data['layers'] or layer == reference:
            raise ValueError('Reference backing requires a distinct declared copper layer')
    clearance = policy.get('foreign_copper_clearance_allowance_mm')
    if clearance is not None:
        clearance = positive_number(clearance, 'foreign copper crossover allowance')
    signals = graph.pin_ports(objects['signal_source']) + graph.pin_ports(objects['signal_target'])
    returns = graph.pin_ports(objects['return_source']) + graph.pin_ports(objects['return_target'])
    if len({p['net'] for p in signals}) != 1 or len({p['net'] for p in returns}) != 1:
        raise ValueError('Reference endpoints require consistent signal and return nets')
    signal_net, reference_net = signals[0]['net'], returns[0]['net']
    if not signal_net or not reference_net or signal_net == reference_net:
        raise ValueError('Signal and reference require distinct named nets')

    def roots_for_port(port):
        return {graph.find(i) for i in graph.by_net[reference_net]
                if graph.objects[i].get('port_id') == port['id']}

    shared_roots = set.intersection(*(roots_for_port(p) for p in returns))
    connected_ids = [i for i in graph.by_net[reference_net] if graph.find(i) in shared_roots]
    reference_by_layer = {layer: unary_union([graph.shapes[i] for i in connected_ids
                                            if graph.objects[i]['layer'] == layer])
                          for layer in graph.data['layers']}
    coplanar = {layer: [] for layer in graph.data['layers']}
    corridor_witnesses = []
    for corridor in policy.get('coplanar_reference_corridors', []):
        layer = corridor['signal_layer']
        bounds = corridor['bounds_mm']
        distance = positive_number(corridor['maximum_reference_distance_mm'], 'coplanar reference distance')
        if layer not in coplanar or len(bounds) != 4 or not all(math.isfinite(v) for v in bounds):
            raise ValueError('Invalid coplanar reference corridor')
        x0, y0, x1, y1 = bounds
        if x0 >= x1 or y0 >= y1 or corridor.get('span_axis') != 'y':
            raise ValueError('Coplanar corridor requires ordered bounds and a declared y span')
        window = box(*bounds)
        local = reference_by_layer[layer].intersection(window)
        pieces = list(local.geoms) if hasattr(local, 'geoms') else [local]
        first, last = LineString([(x0, y0), (x1, y0)]), LineString([(x0, y1), (x1, y1)])
        spanning = [part for part in pieces if part.area > 0 and part.intersects(first) and part.intersects(last)]
        guard = unary_union(spanning)
        if not guard.is_empty:
            coplanar[layer].append(guard.buffer(distance).intersection(window))
        corridor_witnesses.append({'id': corridor['id'], 'signal_layer': layer,
            'bounds_mm': bounds, 'maximum_reference_distance_mm': distance,
            'connected_reference_spans_corridor': bool(spanning), 'guard_copper_wkt': guard.wkt})
    lines = {layer: [] for layer in graph.data['layers']}
    zones = {layer: [] for layer in graph.data['layers']}
    route_ids = []
    for i in graph.by_net[signal_net]:
        obj = graph.objects[i]
        if obj['kind'] in ('track', 'arc'):
            line, _ = route_centerline(obj, tolerance)
            lines[obj['layer']].append(line)
            route_ids.append(obj['id'])
        elif obj['kind'] == 'zone':
            zones[obj['layer']].append(graph.shapes[i])
    if not route_ids:
        raise GeometryUnavailable('No explicit signal route for reference-backing projection')
    uncovered, unexplained = [], []
    unsupported_length = 0.
    rows = []
    for layer, parts in lines.items():
        line = unary_union(parts)
        if layer not in layer_map:
            unsupported_length += line.length
            continue
        reference_layer = layer_map[layer]
        opposite_gap = line.difference(reference_by_layer[reference_layer])
        alternative = unary_union(coplanar[layer])
        gap = opposite_gap.difference(alternative)
        uncovered.append(gap)
        row = {'signal_layer': layer, 'reference_layer': reference_layer,
               'route_union_length_mm': line.length, 'uncovered_length_mm': gap.length,
               'opposite_layer_uncovered_length_mm': opposite_gap.length,
               'coplanar_reference_covered_length_mm': opposite_gap.length - gap.length,
               'uncovered_path_wkt': gap.wkt}
        if clearance is not None:
            foreign_ids = [i for i, obj in enumerate(graph.objects)
                           if obj['layer'] == reference_layer and obj['net'] != reference_net]
            # Only actual copper clearance explains a crossing. A hole in an
            # otherwise empty plane is not excused by the total gap budget.
            foreign = unary_union([graph.shapes[i] for i in foreign_ids])
            allowed = foreign.buffer(clearance, quad_segs=32)
            missing = gap.difference(allowed)
            unexplained.append(missing)
            row.update(unexplained_gap_length_mm=missing.length,
                       unexplained_gap_wkt=missing.wkt,
                       crossover_foreign_object_ids=[graph.objects[i]['id'] for i in foreign_ids
                           if graph.shapes[i].distance(gap) <= clearance] if not gap.is_empty else [])
        rows.append(row)
    longest = 0.
    for gap in uncovered:
        parts = []
        def collect(geometry):
            if geometry.geom_type in ('LineString', 'LinearRing'):
                if geometry.length:
                    parts.append(geometry)
            elif hasattr(geometry, 'geoms'):
                for child in geometry.geoms:
                    collect(child)
        collect(gap)
        merged = linemerge(parts) if parts else None
        if merged is not None:
            longest = max(longest, max((g.length for g in merged.geoms), default=0.)
                          if hasattr(merged, 'geoms') else merged.length)
    metrics = {
        'algorithm': VERSION, 'signal_net': signal_net, 'reference_net': reference_net,
        'reference_endpoints_connected': bool(shared_roots),
        'connected_reference_object_ids': [graph.objects[i]['id'] for i in connected_ids],
        'signal_route_object_ids': route_ids,
        'signal_route_union_length_mm': sum(unary_union(parts).length for parts in lines.values()),
        'reference_uncovered_length_mm': sum(g.length for g in uncovered),
        'reference_longest_gap_mm': longest,
        'unsupported_signal_layer_length_mm': unsupported_length,
        'signal_zone_area_mm2': sum(unary_union(parts).area for parts in zones.values()),
        'reference_projection_by_layer': rows, 'reference_geometry_policy': dict(policy),
        'coplanar_reference_corridors': corridor_witnesses,
        'scope': 'All nominated-net track/arc centerlines unioned per layer; only reference copper physically connected to both return pins counts. Declared local coplanar corridors additionally require one continuous ground polygon spanning both corridor ends and a bounded signal-to-ground distance. Isolated islands do not count. These are structural reference-path measurements, without a return-current distribution, noise, inductance or thermal guarantee.',
    }
    if clearance is not None:
        metrics['reference_unexplained_gap_mm'] = sum(g.length for g in unexplained)
    assert all(math.isfinite(metrics[name]) for name in ('reference_uncovered_length_mm', 'reference_longest_gap_mm', 'unsupported_signal_layer_length_mm', 'signal_zone_area_mm2'))
    return metrics
