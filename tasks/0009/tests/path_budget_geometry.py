"""Declared copper-path budgets and routed-width continuity.

Width continuity tests only tracks/arcs in the nominated physical connections.
It does not estimate a pad/plane neck, via ampacity, voltage drop or temperature.
"""
import math
from shapely.geometry import Point,shape
from shapely.ops import unary_union
from sensitive_geometry import route_centerline
from copper_graph import CopperGraph

VERSION = 'copper-path-budget-v2'


def finite_number(value, name, positive=False):
    if type(value) not in (float, int) or not math.isfinite(value) or (positive and value <= 0):
        raise ValueError('Invalid ' + name)
    return float(value)


def path_budget_metrics(graph, legs, policy, budget=768, routes=None):
    if policy.get('version') != VERSION or not legs:
        raise ValueError('Explicit supported copper-path budget and legs required')
    factor = finite_number(policy.get('endpoint_distance_factor'), 'endpoint distance factor', True)
    allowance = finite_number(policy.get('escape_allowance_mm'), 'escape allowance', True)
    if factor < 1:
        raise ValueError('Endpoint distance factor must be at least one')
    width = policy.get('minimum_routed_track_width_mm')
    width_graph = None
    escape_rows=[]
    excluded = []
    if width is not None:
        width = finite_number(width, 'minimum routed track width', True)
        tolerance = finite_number(policy.get('width_tolerance_mm'), 'width tolerance', True)
        if tolerance > .001:
            raise ValueError('Excessive width comparison tolerance')
        nets = set()
        for leg in legs:
            nets.update(p['net'] for p in graph.pin_ports(leg['source']) + graph.pin_ports(leg['target']))
        escape_objects=set();escape_rows=[]
        for escape in policy.get('terminal_escapes',[]):
            if width is None:raise ValueError('Terminal escape requires a width policy')
            ports=graph.pin_ports(escape['pin']);radius=finite_number(escape.get('radius_mm'),'escape radius',True)
            minimum=finite_number(escape.get('minimum_width_mm'),'escape width',True)
            maximum=finite_number(escape.get('max_union_length_mm'),'escape length',True)
            if radius>2. or minimum<.2 or minimum>width or maximum>5. or escape.get('layer') not in graph.data['layers']:
                raise ValueError('Invalid terminal escape budget')
            region=unary_union([Point(p['position_mm']).buffer(radius) for p in ports])
            eligible=[o for o in graph.objects if o['net']==ports[0]['net'] and o['layer']==escape['layer'] and o['kind'] in ('track','arc')
                and minimum-tolerance<=o['width_mm']<width-tolerance and region.covers(shape(o['geometry']))]
            length=unary_union([route_centerline(o,.001)[0] for o in eligible]).length if eligible else 0.
            escape_rows.append(dict(pin=escape['pin'],layer=escape['layer'],radius_mm=radius,minimum_width_mm=minimum,
                union_length_mm=length,allowed_union_length_mm=maximum,excess_mm=max(0.,length-maximum),object_ids=[o['id'] for o in eligible]))
            escape_objects.update(o['id'] for o in eligible)
        retained = []
        for obj in graph.objects:
            if obj['net'] in nets and obj['kind'] in ('track', 'arc') and finite_number(
                    obj['width_mm'], 'exported routed track width', True) < width - tolerance and obj['id'] not in escape_objects:
                excluded.append(obj['id'])
            else:
                retained.append(obj)
        width_graph = CopperGraph(dict(graph.data, objects=retained))

    def roots(copper, pin):
        ports = copper.pin_ports(pin)
        ids = {p['id'] for p in ports}
        return {copper.find(i) for i in copper.by_net[ports[0]['net']]
                if copper.objects[i]['kind'] == 'pad' and copper.objects[i]['port_id'] in ids}

    rows = []
    if routes is not None and len(routes)!=len(legs):raise ValueError('Witness count differs from nominated legs')
    for index,leg in enumerate(legs):
        result = routes[index] if routes is not None else graph.shortest_path(leg['source'], leg['target'], budget)
        if result['source']!=leg['source'] or result['target']!=leg['target']:raise ValueError('Witness endpoints differ from nominated pins')
        a, b = graph.pin_ports(leg['source']), graph.pin_ports(leg['target'])
        endpoint_distance = min(math.dist(p['position_mm'], q['position_mm']) for p in a for q in b)
        allowed = factor * endpoint_distance + allowance
        rows.append(dict(source=leg['source'], target=leg['target'], net=result['net'],
            connected=result['connected'], endpoint_distance_mm=endpoint_distance,
            planar_length_mm=result['planar_length_mm'], allowed_planar_length_mm=allowed,
            path_allowance_excess_mm=max(0., result['planar_length_mm'] - allowed) if result['connected'] else None,
            layer_transitions=result.get('layer_transitions'),
            width_connected=bool(roots(width_graph, leg['source']) & roots(width_graph, leg['target']))
                if width_graph is not None else None))
    connected = all(row['connected'] for row in rows)
    return dict(path_budget_legs=rows,terminal_escapes=escape_rows,max_terminal_escape_excess_mm=max([r['excess_mm'] for r in escape_rows] or [0.]),
        max_path_allowance_excess_mm=max(row['path_allowance_excess_mm'] for row in rows) if connected else 0.,
        max_path_layer_transitions=max(row['layer_transitions'] for row in rows) if connected else 0,
        paths_without_minimum_routed_width=sum(row['width_connected'] is False for row in rows),
        excluded_narrow_route_object_ids=excluded, path_geometry_policy=dict(policy),
        path_budget_scope='Actual shortest copper paths compared with declared endpoint-distance and escape budgets. Width continuity preserves all pads, vias, zones and parallel wide bypasses while excluding narrow tracks/arcs. No pad/zone-neck, via ampacity, voltage-drop, thermal, EM or timing-performance acceptance.')
