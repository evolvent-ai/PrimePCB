"""Native-certified same-layer replacement witnesses from whole-board search."""
import json
from pathlib import Path
import sys
import pcbnew as k
from channel_geometry import free_channel_domain,find_channel
from pcb_route_geometry import normalize,length,simplify
from pcb_layout import Probe


def check_global_channel_use(request):
    candidate=Path(request['candidate']);work=Path(request['work']);pcb=request['pcb'];params=request['parameters']
    data=json.loads(Path(request['geometry']).read_text(encoding='utf-8'))
    board=k.LoadBoard(str(candidate));edges,chains,pads,vias,arcs=normalize(board)
    protected=set(pcb['layout_quality']['routing']['protected_nets'])|set(pcb['layout_quality']['routing']['plane_nets'])
    eligible=[]
    for chain in chains:
        if chain[0]['net'] in protected:continue
        points=[chain[0]['a']]+[e['b'] for e in chain]
        old=sum(length(a,b) for a,b in zip(points,points[1:]));a,b=points[0],points[-1]
        dx,dy=abs(b[0]-a[0]),abs(b[1]-a[1]);lower=max(dx,dy)+(2**.5-1)*min(dx,dy)
        if old-lower>=params['minimum_search_excess_mm']:eligible.append((old-lower,chain,points,old))
    eligible.sort(key=lambda row:(-row[0],row[1][0]['net'],row[2]))
    probe=Probe(board,edges,candidate,pcb,work);attempts=[];witnesses=[]
    for excess,chain,points,old in eligible[:params['max_chains']]:
        exemplar=chain[0];layer=board.GetLayerName(exemplar['layer']);rules=pcb['rules']
        free=free_channel_domain(data,exemplar['net'],layer,exemplar['width'],rules['clearance_mm'],
                                 rules['edge_clearance_mm'],rules['hole_clearance_mm'])
        result=find_channel(free,points[0],points[-1],grid_mm=params['grid_mm'],max_expanded=params['max_expanded'])
        row=dict(net=exemplar['net'],layer=layer,width_mm=exemplar['width'],original_path_mm=points,
                 original_length_mm=old,geometric_excess_mm=excess,free_domain_wkt=free.wkt,search=result)
        attempts.append(row)
        if result['status']!='FOUND':continue
        path=simplify(result['path_mm']);row['replacement_path_mm']=path
        row['length_reduction_mm']=old-result['length_mm']
        if row['length_reduction_mm']<params['minimum_search_excess_mm']:
            row['native_probe']='NOT_REQUESTED_NO_MATERIAL_GEOMETRIC_SHORTENING';continue
        if probe.count>=params['max_native_probes']:
            row['native_probe']='BLOCKED_DECLARED_PROBE_BUDGET';continue
        witness=probe.test(removed={i for e in chain for i in e['ids']},path=path,exemplar=exemplar,
                           rule='whole_board_channel_alternative',original=points)
        row['native_probe']='PASS' if witness else 'REJECTED_BY_NATIVE_DRC'
        if witness:
            witness.update(layer=layer,width_mm=exemplar['width'],original_length_mm=old,
                replacement_length_mm=result['length_mm'],length_reduction_mm=row['length_reduction_mm'],
                engineering_risk_acceptance='PENDING; shortening is not proof of an electrically superior layout')
            witnesses.append(witness)
    return dict(schema='pcb-global-channel-witness-v1',status='MEASURED',eligible_chains=len(eligible),
        examined_chains=len(attempts),unexamined_chains=max(0,len(eligible)-len(attempts)),attempts=attempts,
        native_probes=probe.count,witnesses=witnesses,
        scope='Bounded same-layer search across actual board boundary, other-net filled copper, NPTH holes and track keepouts. '
              'Replacements preserve width/layer and require refilled native DRC connectivity/manufacturing. '
              'No added layer transitions, whole-net rip-up, global optimality, EM/thermal or engineering defect claim.')


if __name__=='__main__':
    request=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    try:result=check_global_channel_use(request)
    except Exception as exc:result=dict(status='ERROR',error=str(exc),type=type(exc).__name__)
    Path(request['output']).write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8')
    raise SystemExit(2 if result['status']=='ERROR' else 0)
