"""Reject a route simplification witness that destroys declared reference backing."""
import json
import pcbnew as k
from copper_export import export_filled_copper_geometry
from copper_graph import CopperGraph
from reference_geometry import reference_metrics

def check_reference_replacement(board,target,pcb,net,work):
    refs=[]
    for rule in pcb.get('engineering',{}).get('rules',[]):
        if rule['method']!='return_reference':continue
        ref,pin=rule['objects']['signal_source']
        pads=[p for f in board.GetFootprints() if f.GetReference()==ref for p in f.Pads() if p.GetNumber()==pin]
        if pads and pads[0].GetNetname()==net:refs.append(rule)
    if not refs:return True
    candidate=k.LoadBoard(str(target));k.ZONE_FILLER(candidate).Fill(candidate.Zones());k.SaveBoard(str(target),candidate)
    data=export_filled_copper_geometry(candidate,target,work/'replacement-copper.json')
    if not isinstance(data,dict):data=json.loads((work/'replacement-copper.json').read_text())
    graph=CopperGraph(data);rows=[]
    for rule in refs:
        metrics=reference_metrics(graph,rule['objects'],rule['parameters']['reference_geometry_policy'])
        bounds=rule['parameters']['acceptance']['bounds']
        checked={name:metrics[name] for name in bounds if name in metrics}
        failures={name:dict(value=value,bounds=bounds[name]) for name,value in checked.items() if not bounds[name].get('min',-float('inf'))<=value<=bounds[name].get('max',float('inf'))}
        if not metrics.get('reference_endpoints_connected',False):failures['reference_endpoints_connected']=False
        rows.append(dict(rule_id=rule['id'],measurements=checked,failures=failures))
    (work/'replacement-reference-check.json').write_text(json.dumps(rows,indent=2))
    return all(not row['failures'] for row in rows)
