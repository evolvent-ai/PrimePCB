"""Task0004 all-contact path witnesses for duplicated switch pin numbers."""
from copy import copy
import math

def all_physical_path_metrics(graph,legs,policy,budget):
    if policy.get('version')!='all-physical-contact-paths-v1' or not legs:
        raise ValueError('Explicit all-contact path policy and legs required')
    factor,allowance=policy.get('endpoint_distance_factor'),policy.get('escape_allowance_mm')
    if any(type(v) not in (int,float) or not math.isfinite(v) for v in [factor,allowance]) or factor<1 or allowance<=0:
        raise ValueError('Invalid all-contact route allowance')
    # Alias lookup only: copper objects/coordinates/connectivity are unchanged.
    view=copy(graph);view.by_port=dict(graph.by_port);view.paths={}
    rows=[]
    for leg in legs:
        sources,targets=graph.pin_ports(leg['source']),graph.pin_ports(leg['target'])
        if len(sources)*len(targets)>16:raise ValueError('Excess physical contacts in declared pair')
        for a in sources:
            for b in targets:
                aa,bb=('__physical_port__',a['id']),('__physical_port__',b['id'])
                view.by_port[aa]=[a];view.by_port[bb]=[b]
                m=view.shortest_path(aa,bb,budget)
                distance=math.dist(a['position_mm'],b['position_mm']);allowed=factor*distance+allowance
                rows.append(dict(source=leg['source'],target=leg['target'],source_port_id=a['id'],target_port_id=b['id'],
                    source_position_mm=a['position_mm'],target_position_mm=b['position_mm'],net=m['net'],
                    connected=m['connected'],planar_length_mm=m['planar_length_mm'],layer_transitions=m.get('layer_transitions'),
                    endpoint_distance_mm=distance,allowed_planar_length_mm=allowed,
                    path_allowance_excess_mm=max(0.,m['planar_length_mm']-allowed) if m['connected'] else None))
    connected=all(r['connected'] for r in rows)
    return dict(connected=connected,physical_path_legs=rows,physical_pair_count=len(rows),
        max_physical_path_allowance_excess_mm=max(r['path_allowance_excess_mm'] for r in rows) if connected else 0.,
        max_physical_path_layer_transitions=max(r['layer_transitions'] for r in rows) if connected else 0,
        all_physical_path_policy=dict(policy),scope='Every current physical source/target contact pair; no logical pin-number merging, no movement of copper or electrical shorting. Author route budget, not current/noise/EM qualification.')
