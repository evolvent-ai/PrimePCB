"""Object-level structural witnesses; these are not field/current simulations."""
import math
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from copper_graph import GeometryUnavailable


def paths(graph, legs, budget=768):
    if not legs:
        raise ValueError('An engineering path needs explicit copper legs')
    rows = [graph.shortest_path(leg['source'], leg['target'], budget) for leg in legs]
    return dict(legs=rows, connected=all(r['connected'] for r in rows),
                planar_length_mm=sum(r['planar_length_mm'] or 0 for r in rows),
                layer_transitions=sum(r.get('layer_transitions', 0) for r in rows),
                scope='Sum of nominated copper legs; component interiors excluded; no EM loop inductance claim')


def functional_flow(graph, objects, budget=768):
    stages = []
    for stage in objects['stages']:
        ports = [p for p in graph.ports if p['reference'] in stage['references']]
        if not ports or set(stage['references']) - {p['reference'] for p in ports}:
            raise ValueError('Unknown or empty functional stage')
        hull = unary_union([Point(p['position_mm']) for p in ports]).convex_hull
        stages.append(dict(id=stage['id'], references=stage['references'],
                           physical_port_ids=[p['id'] for p in ports], port_hull_wkt=hull.wkt))
    return dict(paths(graph, objects['legs'], budget), stages=stages,
                directed_chain=objects['directed_chain'],
                qualification='Schematic-declared direction; geometry does not infer electrical direction')


def return_reference(graph, objects, budget=768):
    signal = graph.shortest_path(objects['signal_source'], objects['signal_target'], budget)
    returning = graph.shortest_path(objects['return_source'], objects['return_target'], budget)
    metrics = dict(signal=signal, returning=returning,
                   connected=signal['connected'] and returning['connected'],
                   reference_net=graph.pin_ports(objects['return_source'])[0]['net'],
                   reference_projection=[], layer_transition_points=[])
    if not metrics['connected']:
        return metrics
    points = signal['path']
    # Report every copper-layer projection explicitly. Which layer is an
    # electromagnetic reference is a separate physical-model qualification.
    for a, b in zip(points, points[1:]):
        if a['layer'] != b['layer']:
            metrics['layer_transition_points'].append(dict(xy_mm=a['xy_mm'], layers=[a['layer'], b['layer']]))
            continue
        line = LineString([a['xy_mm'], b['xy_mm']])
        if line.length == 0:
            continue
        for layer in graph.data['layers']:
            copper = graph.layer_geometry(metrics['reference_net'], layer)
            uncovered = line.difference(copper)
            metrics['reference_projection'].append(dict(signal_layer=a['layer'], copper_layer=layer,
                path_wkt=line.wkt, uncovered_path_wkt=uncovered.wkt,
                uncovered_length_mm=uncovered.length, projected_covered_length_mm=line.length-uncovered.length))
    s = graph.pin_ports(objects['return_source']); t = graph.pin_ports(objects['return_target'])
    from board_distance import BoardDistance
    metric = BoardDistance(graph.data).distance
    lower = min(metric(a['position_mm'], b['position_mm']) for a in s for b in t)
    metrics.update(return_planar_length_mm=returning['planar_length_mm'],
                   return_geometric_lower_bound_mm=lower,
                   return_detour_mm=returning['planar_length_mm']-lower,
                   scope='Actual nominated return copper path plus layerwise projection gaps; not a return-current distribution or reference-plane guarantee')
    return metrics


def power_branch(graph, objects, budget=768):
    feed = paths(graph, objects['feed_legs'], budget)
    returning = paths(graph, objects['return_legs'], budget)
    nets = sorted({leg['net'] for branch in [feed, returning] for leg in branch['legs']})
    return dict(feed=feed, returning=returning, connected=feed['connected'] and returning['connected'],
                net_geometry=[graph.net_geometry(net) for net in nets],
                parallel_contact_groups=objects.get('parallel_contact_groups', []),
                scope='Branch geometry including all same-net copper; no single-width current rating or parallel-current allocation. Quantitative bottlenecks require a qualified field/resistance model.')


def board_organization(graph, objects):
    rows = [graph.net_geometry(net) for net in objects['nets']]
    via_roles = []
    for net in objects['nets']:
        for via in graph.net_geometry(net)['via_ids']:
            via_roles.append(dict(via_id=via, net=net, declared_net_role=objects['net_roles'][net],
                role_status='Net role is not proof of individual via usefulness'))
    return dict(nets=rows, vias=via_roles,
                scope='Full-board copper/layer/role inventory; obstacle-valid local replacement witnesses are separate. No global optimality or via-count penalty.')
