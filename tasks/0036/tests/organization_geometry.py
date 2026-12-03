"""Board-wide route resource budgets, independent of object subdivision.

The pad-center spanning tree is a placement-dependent comparison reference,
not an obstacle-aware optimum or a physical lower bound for Steiner routing.
"""
import math
from shapely.geometry import LineString
from shapely.ops import unary_union
from copper_graph import GeometryUnavailable
from sensitive_geometry import positive_number, route_centerline

VERSION = 'board-route-organization-v1'


def route_union_length(parts):
    # KiCad coordinates use integer nanometres. Doing the line union in those
    # units keeps duplicate/split diagonal tracks collinear instead of letting
    # floating-point mm conversion count overlapping tracks more than once.
    # Arc tessellation is rounded by at most 0.5 nm per coordinate, below the
    # declared chord tolerance; this does not snap unrelated nearby conductors.
    scale = 1_000_000
    lines = [LineString([(round(x*scale), round(y*scale)) for x,y in line.coords])
             for line in parts if line.length > 0]
    return unary_union(lines).length / scale


def port_tree_length(ports, limit, metric=math.dist):
    if not ports or len(ports) > limit:
        raise GeometryUnavailable('Port inventory exceeds organization geometry budget')
    points = []
    for port in ports:
        point = port.get('position_mm')
        if not isinstance(point, (tuple, list)) or len(point) != 2 or any(
                isinstance(x, bool) or not isinstance(x, (float,int)) or not math.isfinite(x) for x in point):
            raise ValueError('Invalid organization port coordinates')
        points.append(tuple(point))
    connected, pending, total = {0}, set(range(1, len(points))), 0.
    while pending:
        distance, _, target = min((metric(points[a], points[b]), a, b) for a in connected for b in pending)
        total += distance
        connected.add(target)
        pending.remove(target)
    return total


def organization_metrics(graph, objects, policy):
    if policy.get('version') != VERSION:
        raise ValueError('Unsupported board organization policy')
    factor = positive_number(policy.get('route_tree_factor'), 'route tree factor')
    allowance = positive_number(policy.get('terminal_and_obstacle_allowance_mm'), 'route allowance')
    tolerance = positive_number(policy.get('arc_chord_tolerance_mm'), 'organization arc tolerance')
    if tolerance > .01 or factor < 1:
        raise ValueError('Invalid organization tessellation or route factor')
    limit = policy.get('max_ports_per_net')
    if type(limit) is not int or limit < 2:
        raise ValueError('Invalid organization port inventory limit')
    planes = policy.get('plane_nets')
    allowed_zones = policy.get('zone_allowed_nets')
    if not isinstance(planes, list) or not isinstance(allowed_zones, list) or not set(planes) <= set(allowed_zones):
        raise ValueError('Explicit plane and allowed-zone roles required')
    declared = objects.get('nets')
    roles = objects.get('net_roles')
    active = {p['net'] for p in graph.ports if sum(q['net'] == p['net'] for q in graph.ports) > 1}
    if not isinstance(declared, list) or len(declared) != len(set(declared)) or set(declared) != active:
        raise ValueError('Whole-board organization must cover every multi-port net')
    if not isinstance(roles, dict) or set(roles) != active or not all(roles.values()):
        raise ValueError('Whole-board organization requires a role for every covered net')
    if not set(planes) <= active or not set(allowed_zones) <= active:
        raise ValueError('Unknown plane/zone exception')
    from board_distance import BoardDistance
    metric = BoardDistance(graph.data).distance if policy.get("distance_metric") == "board-geodesic-v1" else math.dist
    rows = []
    for net in sorted(active):
        ports = [p for p in graph.ports if p['net'] == net]
        reference_length = port_tree_length(ports, limit, metric)
        lines = {layer: [] for layer in graph.data['layers']}
        zones = []
        ids = []
        for i in graph.by_net[net]:
            obj = graph.objects[i]
            if obj['kind'] in ('track','arc'):
                line, _ = route_centerline(obj, tolerance)
                lines[obj['layer']].append(line)
                ids.append(obj['id'])
            elif obj['kind'] == 'zone':
                zones.append(graph.shapes[i])
        lengths = {layer: route_union_length(parts) for layer, parts in lines.items()}
        length = sum(lengths.values())
        exempt = net in planes
        zone_area = unary_union(zones).area if net not in allowed_zones else 0.
        rows.append({'net': net, 'declared_role': roles[net], 'physical_port_ids': [p['id'] for p in ports],
            'route_object_ids': ids, 'route_union_length_by_layer_mm': lengths,
            'route_union_length_mm': length, 'port_tree_reference_length_mm': reference_length,
            'positive_route_expansion_mm': max(0., length-reference_length) if not exempt else 0.,
            'route_allowance_excess_mm': max(0., length-(factor*reference_length+allowance)) if not exempt else 0.,
            'nonpermitted_zone_area_mm2': zone_area, 'plane_role_exempt_from_route_cost': exempt,
            'physical_via_ids': graph.net_geometry(net)['via_ids']})
    return {'algorithm': VERSION, 'covered_nets': sorted(active), 'net_count': len(active), 'nets': rows,
        'aggregate_route_expansion_mm': sum(row['positive_route_expansion_mm'] for row in rows),
        'worst_net_route_allowance_excess_mm': max(row['route_allowance_excess_mm'] for row in rows),
        'nonpermitted_zone_area_mm2': sum(row['nonpermitted_zone_area_mm2'] for row in rows),
        'organization_geometry_policy': dict(policy),
        'scope': 'Every multi-port net included; actual track/arc centerlines unioned per layer and compared with placement-dependent pad-center spanning trees. Ground-plane/stitching route cost is exempt by explicit role; power-plane zones are allowed. Vias and layer allocation are reported without a count-based redundancy verdict. This is a declared whole-board route-expansion budget, not channel optimality, a Steiner lower bound, individual-via redundancy, current capacity, noise or EM qualification.'}
