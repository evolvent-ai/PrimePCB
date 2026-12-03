"""Numerical PCB acceptance conditions and task configuration validation."""
import json


def graph(ctx):
    from copper_graph import CopperGraph
    return ctx.once('copper_graph',lambda:CopperGraph(json.loads(ctx.evidence.path('native/copper.json').read_text(encoding='utf-8'))))


def apply_endpoint_budget(rule, metrics):
    import math
    policy=rule['parameters'].get('endpoint_budget')
    if not policy:return metrics
    factor=policy['distance_factor'];allowance=policy['escape_allowance_mm']
    legs=[metrics['returning']] if rule['method']=='return_reference' else metrics.get('legs',[metrics])
    rows=[]
    for leg in legs:
        path=leg.get('path',[])
        if not path:raise ValueError('Missing physical path for endpoint budget')
        distance=math.dist(path[0]['xy_mm'],path[-1]['xy_mm'])
        allowed=factor*distance+allowance
        rows.append(dict(endpoint_distance_mm=distance,allowed_length_mm=allowed,actual_length_mm=leg['planar_length_mm']))
    key='return_budget_excess_mm' if rule['method']=='return_reference' else 'endpoint_budget_excess_mm'
    metrics[key]=max([max(0.,r['actual_length_mm']-r['allowed_length_mm']) for r in rows]or[0.])
    metrics['endpoint_budget_legs']=rows
    return metrics


def measured(rule, ctx, metrics):
    from math import isfinite, inf
    from spice import EvaluationError
    metrics = apply_endpoint_budget(rule, metrics)
    artifact = ctx.evidence.write('structural/' + rule['id'] + '/measurements.json', metrics)
    limit = rule['parameters'].get('acceptance')
    if not isinstance(limit, dict) or not limit.get('bounds'):
        raise EvaluationError('Missing numerical acceptance bounds')
    failures = []
    for field, bounds in limit['bounds'].items():
        value = metrics.get(field)
        if type(value) not in (float, int) or not isfinite(value):
            raise EvaluationError('Missing or non-finite acceptance measurement: ' + field)
        if not bounds.get('min', -inf) <= value <= bounds.get('max', inf):
            failures.append(dict(field=field, value=value, bounds=bounds))
    return dict(status='FAIL' if failures else 'PASS', measurements=metrics,
                evidence=[artifact], violations=failures)


def pin_path(rule,ctx):
    from copper_graph import GeometryUnavailable
    try:
        metrics=graph(ctx).shortest_path(rule['objects']['source'],rule['objects']['target'],
                                        rule['parameters'].get('max_visibility_vertices',768))
    except GeometryUnavailable as exc:
        artifact=ctx.evidence.write('structural/'+rule['id']+'/unavailable.json',dict(reason=str(exc)))
        return dict(status='BLOCKED',reason='GEOMETRY_METHOD_LIMIT: '+str(exc),evidence=[artifact])
    if not metrics['connected']:
        artifact=ctx.evidence.write('structural/'+rule['id']+'/measurements.json',metrics)
        return dict(status='FAIL',reason='NO_PHYSICAL_COPPER_PATH',measurements=metrics,evidence=[artifact])
    policy=rule['parameters'].get('path_geometry_policy')
    if policy is not None:
        from path_budget_geometry import path_budget_metrics
        metrics.update(path_budget_metrics(graph(ctx),[rule['objects']],policy,
            rule['parameters'].get('max_visibility_vertices',768)))
    return measured(rule,ctx,metrics)




def sensitive_exposure(rule,ctx):
    copper = graph(ctx)
    victim, aggressor = rule['objects']['victim'], rule['objects']['aggressor']
    metrics = copper.exposure(victim, aggressor)
    policy = rule['parameters'].get('exposure_geometry_policy')
    if policy is not None:
        from copper_graph import GeometryUnavailable
        from sensitive_geometry import exposure_metrics
        try:
            metrics.update(exposure_metrics(copper, victim, aggressor, policy))
        except GeometryUnavailable as exc:
            artifact = ctx.evidence.write('structural/'+rule['id']+'/unavailable.json',dict(reason=str(exc)))
            return dict(status='BLOCKED',reason='GEOMETRY_METHOD_LIMIT: '+str(exc),evidence=[artifact])
    return measured(rule,ctx,metrics)


def structural(rule,ctx):
    from copper_graph import GeometryUnavailable
    import engineering_geometry as geometry
    methods={'functional_flow':geometry.functional_flow,'local_copper_loop':geometry.paths,
             'return_reference':geometry.return_reference,'power_branch':geometry.power_branch,
             'board_organization':geometry.board_organization}
    try:
        objects=rule['objects']
        args=[graph(ctx),objects['legs'] if rule['method']=='local_copper_loop' else objects]
        budget=rule['parameters'].get('max_visibility_vertices',768)
        if rule['method']!='board_organization':
            args.append(budget)
        witness_policy=rule['parameters'].get('path_geometry_policy',{})
        if rule['method']=='power_branch' and witness_policy.get('path_metric')=='feasible-copper-path-v1':
            from power_path_witness import power_branch_metrics
            witness_metrics=power_branch_metrics(graph(ctx),objects,witness_policy,rule['parameters']['acceptance']['bounds'])
            if witness_metrics is not None:return measured(rule,ctx,witness_metrics)
        metrics=methods[rule['method']](*args)
        policy=rule['parameters'].get('path_geometry_policy')
        if policy is not None:
            from path_budget_geometry import path_budget_metrics
            if rule['method']=='local_copper_loop':
                legs=objects['legs']
            elif rule['method']=='power_branch':
                legs=objects['feed_legs']+objects['return_legs']
            else:
                raise ValueError('Path policy requires explicit local or power legs')
            metrics.update(path_budget_metrics(graph(ctx),legs,policy,budget))
        policy=rule['parameters'].get('reference_geometry_policy')
        if policy is not None:
            if rule['method']!='return_reference':
                raise ValueError('Reference policy requires return_reference')
            from reference_geometry import reference_metrics
            metrics.update(reference_metrics(graph(ctx),objects,policy))
            metrics['connected']=metrics['connected'] and metrics['reference_endpoints_connected']
        policy=rule['parameters'].get('organization_geometry_policy')
        if policy is not None:
            if rule['method']!='board_organization':
                raise ValueError('Organization policy requires board_organization')
            from organization_geometry import organization_metrics
            metrics.update(organization_metrics(graph(ctx),objects,policy))
    except GeometryUnavailable as exc:
        artifact=ctx.evidence.write('structural/'+rule['id']+'/unavailable.json',dict(reason=str(exc)))
        return dict(status='BLOCKED',reason='GEOMETRY_METHOD_LIMIT: '+str(exc),evidence=[artifact])
    if metrics.get('connected') is False:
        artifact=ctx.evidence.write('structural/'+rule['id']+'/measurements.json',metrics)
        return dict(status='FAIL',reason='NO_PHYSICAL_COPPER_PATH',measurements=metrics,evidence=[artifact])
    return measured(rule,ctx,metrics)


def coverage(rule,ctx):
    contract=ctx.pcb['engineering']
    declared=contract.get('coverage',{})
    needed={'functional','local_loops','sensitive','return','power','global','layout_parasitics'}
    missing=needed-declared.keys()
    registered={r['id']:r for r in contract['rules']}
    dimensions_without_mandatory_rules=[dimension for dimension in needed if not any(registered[rid]['severity']=='hard' for rid in declared.get(dimension,{}).get('rule_ids',[]) if rid in registered)]
    missing_instances={dimension:[rid for rid in row.get('rule_ids',[]) if rid not in registered]
                       for dimension,row in declared.items()}
    # Requirement-tagged rules are the authoritative inventory of what the
    # benchmark implements. Require every such rule to appear in the matching
    # dimension so a stray loop, per-net geometry check, or parasitic case
    # cannot silently disappear from the published coverage map.
    requirement_dimensions={
        'functional_signal_flow':'functional',
        'local_feedback':'local_loops','local_bypass':'local_loops','local_bias':'local_loops','local_timing':'local_loops','local_current_loop':'local_loops',
        'sensitive_node_exposure':'sensitive',
        'return_path':'return','reference_continuity':'return','shared_return':'return',
        'current_path':'power','copper_bottleneck':'power','dc_voltage_drop':'power',
        'board_routing':'global',
        'operating_case_simulation':'layout_parasitics','pcb_parasitic_cases':'layout_parasitics',
    }
    expected={dimension:set() for dimension in needed}
    for row in contract['rules']:
        for requirement_id in row.get('requirement_ids',[]):
            dimension=requirement_dimensions.get(requirement_id)
            if dimension:
                expected[dimension].add(row['id'])
        # Per-net copper topology is both a whole-board inventory and an
        # input to the power/current-path review.
        if row.get('method')=='net_geometry' and set(row.get('requirement_ids',[])) & {'current_path','dc_voltage_drop','board_routing'}:
            expected['global'].add(row['id'])
            if 'current_path' in row.get('requirement_ids',[]) or 'dc_voltage_drop' in row.get('requirement_ids',[]):
                expected['power'].add(row['id'])
    missing_requirements={dimension:sorted(ids-set(declared.get(dimension,{}).get('rule_ids',[])))
                      for dimension,ids in expected.items() if ids-set(declared.get(dimension,{}).get('rule_ids',[]))}
    empty=[dimension for dimension,row in declared.items() if not row.get('rule_ids') and row.get('status')!='APPROVED_NOT_APPLICABLE']
    metrics=dict(dimensions=declared,missing_dimensions=sorted(missing),missing_instances=missing_instances,
                 dimensions_without_rules=empty,missing_requirements_rules=missing_requirements,
                 required_rule_count=len(registered))
    artifact=ctx.evidence.write('structural/coverage.json',metrics)
    if missing or empty or dimensions_without_mandatory_rules or any(missing_instances.values()) or missing_requirements:
        return dict(status='EVALUATOR_ERROR',reason='MISSING_ENGINEERING_OBJECT_RULES',evidence=[artifact])
    return dict(status='PASS', measurements=metrics, evidence=[artifact])


HANDLERS={'pin_path':pin_path,'sensitive_exposure':sensitive_exposure}
HANDLERS.update({name:structural for name in ['functional_flow','local_copper_loop','return_reference','power_branch','board_organization']})

