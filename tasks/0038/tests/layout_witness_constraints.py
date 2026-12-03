"""Validate copper simplifications against simultaneous electrical-layout limits."""
import json
import pcbnew as k
from copper_export import export_filled_copper_geometry


def _known_reference_failure(rule,metrics):
    """A finite failed existing conjunct already rejects this candidate."""
    import math
    failed=[]
    for name,interval in rule['parameters']['acceptance']['bounds'].items():
        if name not in metrics:continue
        value=metrics[name]
        if type(value) in (int,float) and math.isfinite(value) and not interval.get('min',-math.inf)<=value<=interval.get('max',math.inf):failed.append(name)
    return failed


def validate_replacement(board, target, pcb, work, changed_net=None):
    import engineering_rules
    candidate=k.LoadBoard(str(target))
    if not candidate:raise ValueError('Cannot load route replacement witness')
    for zone in candidate.Zones():zone.UnFill()
    candidate.BuildConnectivity()
    if candidate.Zones() and not k.ZONE_FILLER(candidate).Fill(candidate.Zones()):
        raise RuntimeError('Route replacement zone refill failed')
    k.SaveBoard(str(target),candidate)
    export_filled_copper_geometry(candidate,target,work/'replacement-copper.json')
    class Evidence:
        def path(self,relative):
            if relative!='native/copper.json':raise ValueError('Unexpected witness input')
            return work/'replacement-copper.json'
        def write(self,relative,value):
            q=work/'requirements'/relative;q.parent.mkdir(parents=True,exist_ok=True)
            q.write_text(json.dumps(value,indent=2,allow_nan=False));return str(q)
    class Context:
        evidence=Evidence()
        def __init__(self):self.cache={}
        def once(self,key,fn):
            if key not in self.cache:self.cache[key]=fn()
            return self.cache[key]
    context=Context();checks={};valid=True
    from engineering_rules import graph
    copper=graph(context)
    # Refill can change reference planes as well as the edited signal net.
    from shapely.geometry import shape
    from shapely.ops import unary_union
    export_filled_copper_geometry(board,board.GetFileName(),work/'original-copper.json')
    original=json.loads((work/'original-copper.json').read_text())
    def net_shapes(data):
        groups={}
        for obj in data['objects']:groups.setdefault((obj['net'],obj['layer']),[]).append(shape(obj['geometry']))
        return {key:unary_union(values) for key,values in groups.items()}
    before=net_shapes(original);after=net_shapes(copper.data);changed=set()
    for key in before.keys()|after.keys():
        if key not in before or key not in after or not before[key].equals(after[key]):changed.add(key[0])
    if changed_net is not None:changed.add(changed_net)
    def affected(rule):
        if rule['method']=='board_organization':return True
        def mentioned(value):
            if isinstance(value,dict):return any(mentioned(v) for v in value.values())
            if isinstance(value,list):
                if len(value)==2 and all(isinstance(v,str) for v in value):
                    ports=[p for p in copper.ports if p['reference']==value[0] and p['pad']==value[1]]
                    if ports and any(p['net'] in changed for p in ports):return True
                return any(mentioned(v) for v in value)
            return isinstance(value,str) and value in changed
        return mentioned(rule['objects'])
    import math
    def measured_check(rule,metrics):
        from engineering_rules import apply_endpoint_budget
        metrics=apply_endpoint_budget(rule,metrics);bounds=rule['parameters']['acceptance']['bounds'];fail=[]
        for name,interval in bounds.items():
            value=metrics.get(name)
            if type(value)not in (int,float)or not math.isfinite(value):raise ValueError('Missing replacement metric: '+name)
            if not interval.get('min',-math.inf)<=value<=interval.get('max',math.inf):fail.append(name)
        return dict(status='FAIL'if fail else'PASS',violations=fail,measurements=metrics)
    def witness_result(rule):
        method=rule['method'];parameters=rule['parameters'];policy=parameters.get('path_geometry_policy');objects=rule['objects']
        endpoint=parameters.get('endpoint_budget')
        bounds=parameters['acceptance']['bounds']
        # A feasible physical route suffices to certify a simplification. If
        # none is found within the declared budgets, reject this witness.
        if endpoint and method in {'pin_path','local_copper_loop'} and all(set(v)<={'max'}for v in bounds.values()) and set(bounds)<={'layer_transitions','endpoint_budget_excess_mm','planar_length_mm'}:
            from power_path_witness import WitnessGraph
            solver=WitnessGraph(copper.data);legs=[objects] if method=='pin_path'else objects['legs'];routes=[]
            transitions=int(bounds.get('layer_transitions',{}).get('max',64))
            for leg in legs:
                starts,ends=solver.pin_ports(leg['source']),solver.pin_ports(leg['target'])
                lower=min(math.dist(a['position_mm'],b['position_mm'])for a in starts for b in ends)
                allowed=endpoint['distance_factor']*lower+endpoint['escape_allowance_mm']
                allowed=min(allowed,bounds.get('planar_length_mm',{}).get('max',math.inf))
                row=solver.bounded_witness(leg['source'],leg['target'],allowed,transitions)
                if row is None:return dict(status='FAIL',violations=['NO_SIMULTANEOUS_COPPER_WITNESS'])
                routes.append(row)
            metrics=routes[0] if method=='pin_path'else dict(legs=routes,connected=True,planar_length_mm=sum(r['planar_length_mm']for r in routes),layer_transitions=sum(r['layer_transitions']for r in routes))
            return measured_check(rule,metrics)
        if method=='board_organization':
            from organization_geometry import organization_metrics
            return measured_check(rule,organization_metrics(copper,objects,parameters['organization_geometry_policy']))
        if method=='return_reference':
            from power_path_witness import WitnessGraph
            from reference_geometry import reference_metrics
            solver=WitnessGraph(copper.data);source=objects['return_source'];target_pin=objects['return_target']
            starts,ends=solver.pin_ports(source),solver.pin_ports(target_pin)
            endpoint=parameters.get('endpoint_budget')
            if endpoint is None:return engineering_rules.HANDLERS[method](rule,context)
            lower=min(math.dist(a['position_mm'],b['position_mm'])for a in starts for b in ends)
            allowed=endpoint['distance_factor']*lower+endpoint['escape_allowance_mm']
            returning=solver.bounded_witness(source,target_pin,allowed,64)
            if returning is None:return dict(status='FAIL',violations=['NO_RETURN_COPPER_WITNESS'])
            metrics=reference_metrics(copper,objects,parameters['reference_geometry_policy'])
            metrics.update(returning=returning,connected=metrics['reference_endpoints_connected'],return_planar_length_mm=returning['planar_length_mm'],return_detour_mm=returning['planar_length_mm']-lower)
            return measured_check(rule,metrics)
        if method in {'power_branch','local_copper_loop','functional_flow'} and policy and set(parameters['acceptance']['bounds']) <= {'max_path_allowance_excess_mm','max_path_layer_transitions','paths_without_minimum_routed_width'}:
            from power_path_witness import WitnessGraph
            from path_budget_geometry import path_budget_metrics
            cap=parameters['acceptance']['bounds'].get('max_path_layer_transitions',{}).get('max',32)
            width=policy.get('minimum_routed_track_width_mm');retained=copper.objects
            if width is not None:retained=[o for o in retained if o['kind']not in {'track','arc'}or o['width_mm']>=width-policy['width_tolerance_mm']]
            solver=WitnessGraph(dict(copper.data,objects=retained));routes=[]
            legs=objects['feed_legs']+objects['return_legs'] if method=='power_branch'else objects['legs']
            for leg in legs:
                starts,ends=solver.pin_ports(leg['source']),solver.pin_ports(leg['target'])
                if policy.get('distance_metric')=='board-geodesic-v1':
                    from board_distance import BoardDistance
                    distance=BoardDistance(copper.data).distance
                else:distance=math.dist
                lower=min(distance(a['position_mm'],b['position_mm'])for a in starts for b in ends)
                row=solver.bounded_witness(leg['source'],leg['target'],policy['endpoint_distance_factor']*lower+policy['escape_allowance_mm'],int(cap))
                if row is None:return dict(status='FAIL',violations=['NO_SIMULTANEOUS_COPPER_WITNESS'])
                routes.append(row)
            metrics=path_budget_metrics(copper,legs,policy,routes=routes)
            return measured_check(rule,metrics)
        return engineering_rules.HANDLERS[method](rule,context)
    # Schedule the cheap independent conjunct first. The accepted-witness
    # predicate remains the conjunction of every original affected rule.
    ordered=sorted(pcb['engineering']['rules'],key=lambda rule:rule['method']!='board_organization')
    # A certified failed existing reference condition rejects this optional
    # witness. Errors and incomplete measurements are deferred to the original
    # full evaluation; every possibly accepted witness still executes it all.
    for quick_rule in ordered:
        if quick_rule['method']!='return_reference' or not affected(quick_rule):continue
        try:
            from reference_geometry import reference_metrics
            preliminary=reference_metrics(copper,quick_rule['objects'],quick_rule['parameters']['reference_geometry_policy'])
        except Exception:continue
        early=_known_reference_failure(quick_rule,preliminary)
        if early:
            checks[quick_rule['id']]={'status':'FAIL','violations':early}
            (work/'replacement-requirements.json').write_text(json.dumps(checks,indent=2,allow_nan=False))
            return False
    for rule in ordered:
        if rule['method'] not in engineering_rules.HANDLERS or not affected(rule):continue
        result=witness_result(rule)
        status=result['status']
        if status not in {'PASS','FAIL'}:
            raise RuntimeError('Incomplete route witness requirement: '+rule['id']+': '+status)
        checks[rule['id']]={'status':status,'violations':result.get('violations',[])}
        if status=='FAIL':
            # A mandatory conjunct is false: this candidate witness is rejected.
            # A witness returned as valid still executes every original check.
            valid=False
            break
    (work/'replacement-requirements.json').write_text(json.dumps(checks,indent=2,allow_nan=False))
    return valid


def validate_replacement_in_process(board, target, pcb, work, changed_net=None):
    """Run the unchanged validator in a fresh native process to reclaim memory."""
    from pathlib import Path
    import sys
    from spice import command
    request=Path(work)/'replacement-worker-request.json'
    result=Path(work)/'replacement-worker-result.json'
    request.write_text(json.dumps(dict(original=board.GetFileName(),target=str(target),pcb=pcb,work=str(work),changed_net=changed_net,output=str(result)),allow_nan=False))
    result.unlink(missing_ok=True)
    argv=[sys.executable,str(Path(__file__).resolve()),'--replacement-worker',str(request)]
    # Retry only a native SIGSEGV with the identical request in a fresh process.
    for attempt in range(3):
        proc=command(argv,Path.cwd(),5400)
        if proc.returncode!=-11 or attempt==2:break
    if proc.returncode or not result.is_file():
        raise RuntimeError('Replacement validation worker failed: '+proc.stderr[-1000:])
    row=json.loads(result.read_text())
    if row.get('status')!='OK' or type(row.get('valid')) is not bool:
        raise RuntimeError('Replacement validation worker error: '+row.get('error_type','')+': '+row.get('error','missing result'))
    return row['valid']


if __name__=='__main__':
    from pathlib import Path
    import sys
    if len(sys.argv)!=3 or sys.argv[1]!='--replacement-worker':
        raise ValueError('Expected replacement worker request')
    request=json.loads(Path(sys.argv[2]).read_text())
    try:
        board=k.LoadBoard(request['original'])
        if not board:raise ValueError('Cannot load original board for replacement validation')
        valid=validate_replacement(board,Path(request['target']),request['pcb'],Path(request['work']),request['changed_net'])
        row=dict(status='OK',valid=valid)
    except Exception as exc:
        row=dict(status='ERROR',error_type=type(exc).__name__,error=str(exc))
    Path(request['output']).write_text(json.dumps(row,allow_nan=False))
