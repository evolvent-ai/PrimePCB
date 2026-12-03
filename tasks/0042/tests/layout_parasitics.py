"""Trusted PCB parasitic extraction and layout-SPICE assembly.

The manufacturing-qualified path remains fail-closed.  Benchmark tasks may
opt into ``ENGINEERING_APPROXIMATION`` so a trusted worker derives nominal
R/L/C from real copper geometry and the authored stackup.  The approximation
status and its excluded effects are emitted as evidence; it is never reported
as manufacturing qualification.
"""
from __future__ import annotations
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import copy
import shutil
import sys

from evidence import sha256
from spice import EvaluationError,command,trusted_path,passive_value,NODE,IDENT,validate_netlist,evaluate


class PhysicalModelBlocked(RuntimeError):
    evaluation_status='BLOCKED'


REQUIRED_PHYSICAL_EFFECTS = {
    'dc_resistance', 'inductance', 'mutual_inductance', 'capacitance',
    'dielectric_loss', 'copper_roughness_loss', 'via_barrel_contact',
    'pad_contact', 'package_contact', 'multiport_reduction', 'transient_parity',
}
MANUFACTURING_PARAMETERS = {'layer_stackup', 'finished_copper', 'dielectric_properties', 'via_plating', 'surface_finish'}
EFFECT_PARAMETER_DEPENDENCIES = {
    'dc_resistance': {'finished_copper'},
    'inductance': {'layer_stackup','finished_copper'},
    'mutual_inductance': {'layer_stackup','finished_copper'},
    'capacitance': {'layer_stackup','finished_copper','dielectric_properties'},
    'dielectric_loss': {'layer_stackup','dielectric_properties'},
    'copper_roughness_loss': {'finished_copper','surface_finish'},
    'via_barrel_contact': {'layer_stackup','finished_copper','via_plating'},
    'pad_contact': {'finished_copper'}, 'package_contact': set(),
    'multiport_reduction': set(), 'transient_parity': set(),
}


def _nonempty_text(value):
    return isinstance(value,str) and bool(value.strip())


def _artifact_bindings(rows, label):
    if not isinstance(rows,list) or not rows:
        raise PhysicalModelBlocked(label+' requires nonempty raw evidence')
    result={}
    for row in rows:
        if (not isinstance(row,dict) or not _nonempty_text(row.get('file'))
                or not isinstance(row.get('sha256'),str) or not re.fullmatch('[a-f0-9]{64}',row['sha256'])
                or row['file'] in result):
            raise EvaluationError(label+' requires unique SHA-256-bound trusted files')
        result[row['file']]=row['sha256']
    return result


def simulation_conditions_digest(spec):
    """Bind trusted circuit metadata without introducing a physical-scope cycle."""
    condition=copy.deepcopy(spec)
    condition.get('pcb',{}).pop('physical_contract',None)
    return contract_digest(condition)


def performance_dependencies(contract, spec=None):
    """Resolve trusted claim dependencies; absence preserves strict legacy gates.

    Exclusions are qualified model boundaries, never candidate-controlled N/A.
    Raw exclusion evidence is checked in validate_physical_contract, and the
    resulting plan is hash-bound again by the extracted-model validator.
    """
    if not isinstance(contract,dict):
        raise EvaluationError('Physical contract must be an object')
    if (contract.get('parasitic_model') or {}).get('mode') == 'ENGINEERING_APPROXIMATION':
        return dict(schema='pcb-performance-dependencies-v1', mode='APPROXIMATE',
                    required_effects=['capacitance', 'dc_resistance', 'inductance'],
                    required_parameters=['finished_copper', 'layer_stackup', 'dielectric_properties'],
                    claims=[])
    scope = contract.get('performance_scope')
    if scope is None:
        return dict(schema='pcb-performance-dependencies-v1', mode='LEGACY_FULL',
                    required_effects=sorted(REQUIRED_PHYSICAL_EFFECTS),
                    required_parameters=sorted(MANUFACTURING_PARAMETERS), claims=[])
    if not isinstance(scope, dict) or scope.get('schema') != 'pcb-performance-scope-v1':
        raise EvaluationError('Unsupported performance claim scope')
    claims = scope.get('claims')
    if not isinstance(claims, list) or not claims:
        raise PhysicalModelBlocked('Performance scope requires nonempty bound claims')
    ids=set(); bound_cases=set(); bound_rules=set(); effects=set(); parameters=set()
    for claim in claims:
        if not isinstance(claim, dict) or not _nonempty_text(claim.get('id')) or claim['id'] in ids:
            raise EvaluationError('Performance claim IDs must be unique nonempty strings')
        ids.add(claim['id'])
        for field, seen in [('case_ids',bound_cases), ('rule_ids',bound_rules)]:
            values=claim.get(field)
            if not isinstance(values,list) or not values or any(not _nonempty_text(v) for v in values) or len(values)!=len(set(values)):
                raise EvaluationError('Performance claim needs unique '+field)
            if seen.intersection(values):
                raise EvaluationError('Performance claims must have disjoint '+field+' ownership')
            seen.update(values)
        domain=claim.get('domain',{})
        if not isinstance(domain,dict) or not isinstance(domain.get('analysis'),str) or domain['analysis'] not in {'DC','AC','TRAN'}:
            raise EvaluationError('Performance claim needs DC/AC/TRAN analysis')
        for field in ['frequency_min_hz','frequency_max_hz','temperature_min_c','temperature_max_c']:
            value=domain.get(field)
            if type(value) not in (int,float) or not math.isfinite(value):
                raise EvaluationError('Performance domain needs finite '+field)
        if not 0<=domain['frequency_min_hz']<=domain['frequency_max_hz'] or domain['temperature_min_c']>domain['temperature_max_c']:
            raise EvaluationError('Invalid performance domain range')
        if domain['analysis']=='DC' and domain['frequency_max_hz']!=0:
            raise EvaluationError('DC claim must declare zero frequency')
        if domain['analysis']!='DC' and domain['frequency_max_hz']<=0:
            raise EvaluationError('AC/TRAN claim needs a positive qualified frequency boundary')
        budget=claim.get('error_budget',{})
        maximum=budget.get('maximum_absolute_error') if isinstance(budget,dict) else None
        if (type(maximum) not in (int,float) or not math.isfinite(maximum) or maximum<=0
                or not _nonempty_text(budget.get('quantity')) or not _nonempty_text(budget.get('unit'))):
            raise EvaluationError('Performance claim needs a positive dimensional error budget')
        if not re.fullmatch('[a-f0-9]{64}',str(claim.get('simulation_conditions_sha256',''))):
            raise EvaluationError('Performance claim must bind trusted circuit metadata')
        model_bindings=claim.get('model_bindings')
        if (not isinstance(model_bindings,dict) or any(not _nonempty_text(file)
                or not isinstance(checksum,str) or not re.fullmatch('[a-f0-9]{64}',checksum)
                for file,checksum in model_bindings.items())):
            raise EvaluationError('Performance claim must bind every trusted device-model file')
        bindings=claim.get('case_bindings')
        if not isinstance(bindings,dict) or set(bindings)!=set(claim['case_ids']):
            raise EvaluationError('Performance claim must bind each case and deck hash')
        for binding in bindings.values():
            if not isinstance(binding,dict) or any(not re.fullmatch('[a-f0-9]{64}',str(binding.get(key,''))) for key in ['case_sha256','deck_sha256']):
                raise EvaluationError('Performance case/deck hashes must be SHA-256')
        required=claim.get('required_effects'); needed=claim.get('required_parameters')
        for values, allowed, label in [(required,REQUIRED_PHYSICAL_EFFECTS,'effects'),(needed,MANUFACTURING_PARAMETERS,'parameters')]:
            if not isinstance(values,list) or not values or any(not isinstance(v,str) for v in values) or len(values)!=len(set(values)) or not set(values)<=allowed:
                raise EvaluationError('Unknown, empty or duplicate performance '+label)
        if 'dc_resistance' not in required or 'finished_copper' not in needed:
            raise PhysicalModelBlocked('A copper-network claim must include DC resistance and finished copper')
        necessary=set().union(*(EFFECT_PARAMETER_DEPENDENCIES[e] for e in required))
        if not necessary<=set(needed):
            raise PhysicalModelBlocked('Performance parameter dependencies omitted: '+','.join(sorted(necessary-set(needed))))
        exclusions=claim.get('excluded_effects')
        if not isinstance(exclusions,dict) or set(exclusions)!=(REQUIRED_PHYSICAL_EFFECTS-set(required)):
            raise PhysicalModelBlocked('Every omitted physical effect needs an explicit qualified boundary')
        for effect, exclusion in exclusions.items():
            if not isinstance(exclusion,dict) or not _nonempty_text(exclusion.get('reason')):
                raise PhysicalModelBlocked('Excluded effect lacks qualification evidence: '+effect)
            _artifact_bindings(exclusion.get('qualification_evidence'),'Excluded effect '+effect)
        effects.update(required);parameters.update(needed)
    if spec is not None:
        try:
            case_by_id={c['id']:c for c in spec['cases']}
            actual_cases=set(case_by_id)
            rules=[r for r in spec['pcb']['engineering']['rules'] if r.get('method')=='run_layout_spice_cases']
            rule_cases={r['id']:r['parameters']['case_id'] for r in rules}
            model_files={m['file'] for m in spec.get('models',{}).values()}
        except (KeyError,TypeError,AttributeError) as exc:
            raise EvaluationError('Performance scope requires actual cases, engineering rules and device-model metadata') from exc
        actual_rules={r['id'] for r in rules}
        if bound_cases!=actual_cases or bound_rules!=actual_rules:
            raise PhysicalModelBlocked('Performance claims must cover every actual SPICE case and rule')
        for claim in claims:
            if claim['simulation_conditions_sha256']!=simulation_conditions_digest(spec):
                raise PhysicalModelBlocked('Performance claim circuit conditions are stale: '+claim['id'])
            if set(claim['model_bindings'])!=model_files:
                raise PhysicalModelBlocked('Performance claim must bind every actual device-model file')
            if any(rule_cases[rid] not in claim['case_ids'] for rid in claim['rule_ids']):
                raise EvaluationError('Performance claim rule/case binding mismatch')
            if {rule_cases[rid] for rid in claim['rule_ids']}!=set(claim['case_ids']):
                raise EvaluationError('Performance claim has a case without its actual rule')
            for cid in claim['case_ids']:
                if claim['case_bindings'][cid]['case_sha256']!=contract_digest(case_by_id[cid]):
                    raise PhysicalModelBlocked('Performance claim case definition is stale: '+cid)
    return dict(schema='pcb-performance-dependencies-v1',mode='EXPLICIT_CLAIMS',
                required_effects=sorted(effects),required_parameters=sorted(parameters),claims=copy.deepcopy(claims))


def performance_claim_dependencies(contract, claim, spec=None):
    """Build one isolated extraction scope while retaining the trusted contract."""
    plan=performance_dependencies(contract,spec)
    if plan['mode']=='LEGACY_FULL':return plan
    if not any(row['id']==claim.get('id') for row in plan['claims']):
        raise PhysicalModelBlocked('Unknown performance claim execution scope')
    required_effects=set(claim['required_effects'])
    required_parameters=set(claim['required_parameters'])
    return dict(schema=plan['schema'],mode='EXPLICIT_CLAIMS',
        required_effects=sorted(required_effects),required_parameters=sorted(required_parameters),
        claims=[copy.deepcopy(claim)])


def performance_execution_groups(contract, spec):
    """Return deterministic claim-to-case execution groups.

    Legacy tasks keep their single fully strict extraction scope, but execute
    individual SPICE cases so one failed bench cannot suppress its siblings.
    Explicit claims get independent extraction scopes and claim/case simulations.
    """
    plan=performance_dependencies(contract,spec)
    if plan['mode'] in {'LEGACY_FULL','APPROXIMATE'}:
        rules=[row for row in spec['pcb']['engineering']['rules'] if row.get('method')=='run_layout_spice_cases']
        by_case=defaultdict(list)
        for row in rules:by_case[row['parameters']['case_id']].append(row['id'])
        return [dict(id='legacy_full',dependencies=plan,case_ids=[case['id'] for case in spec['cases']],
                     rule_ids=sorted(rule for values in by_case.values() for rule in values),
                     rules_by_case=dict(by_case),claim=None)]
    result=[]
    for claim in plan['claims']:
        by_case=defaultdict(list)
        for rid in claim['rule_ids']:
            rule=next(row for row in spec['pcb']['engineering']['rules'] if row['id']==rid)
            by_case[rule['parameters']['case_id']].append(rid)
        result.append(dict(id=claim['id'],dependencies=performance_claim_dependencies(contract,claim,spec),
            case_ids=list(claim['case_ids']),rule_ids=list(claim['rule_ids']),
            rules_by_case=dict(by_case),claim=copy.deepcopy(claim)))
    return result


def claim_conditions_digest(claim):
    # Avoid cyclic hashes: certificate contents bind the exclusion reasons,
    # while the enclosing qualification record binds certificate file bytes.
    condition=copy.deepcopy(claim)
    condition['excluded_effects']={effect:dict(reason=row['reason']) for effect,row in claim['excluded_effects'].items()}
    return contract_digest(condition)


def validate_effect_boundaries(data, contract, root):
    plan=performance_dependencies(contract)
    if plan['mode'] in {'LEGACY_FULL','APPROXIMATE'}:return
    if not isinstance(data,dict) or data.get('performance_dependencies_sha256')!=contract_digest(plan):
        raise PhysicalModelBlocked('Model-effect boundary record does not bind current performance claims')
    raw=_artifact_bindings(data.get('raw_artifacts'),'Model-effect boundary')
    for claim in plan['claims']:
        allocated=0.
        for effect, exclusion in claim['excluded_effects'].items():
            for row in exclusion['qualification_evidence']:
                if raw.get(row['file'])!=row['sha256']:
                    raise PhysicalModelBlocked('Excluded effect evidence is not covered by model qualification: '+effect)
                path=trusted_path(root,row['file'])
                if sha256(path)!=row['sha256']:
                    raise EvaluationError('Excluded effect evidence hash mismatch: '+effect)
                try:certificate=json.loads(path.read_text(encoding='utf-8'))
                except (ValueError,UnicodeError) as exc:raise EvaluationError('Invalid effect exclusion JSON: '+effect) from exc
                if (not isinstance(certificate,dict) or certificate.get('schema')!='pcb-effect-exclusion-v1' or certificate.get('status')!='PASS'
                        or certificate.get('claim_id')!=claim['id'] or certificate.get('effect')!=effect
                        or certificate.get('claim_conditions_sha256')!=claim_conditions_digest(claim)
                        or certificate.get('extractor_sha256')!=contract['extractor']['sha256']):
                    raise PhysicalModelBlocked('Stale or invalid effect exclusion certificate: '+effect)
                error=certificate.get('maximum_absolute_error');budget=certificate.get('allocated_absolute_error')
                if (type(error) not in (int,float) or type(budget) not in (int,float)
                        or not math.isfinite(error) or not math.isfinite(budget) or not 0<=error<=budget
                        or not _nonempty_text(certificate.get('unit')) or not _nonempty_text(certificate.get('quantity'))
                        or not _nonempty_text(certificate.get('method'))):
                    raise PhysicalModelBlocked('Effect exclusion needs a valid error bound and raw evidence: '+effect)
                if (certificate['unit']!=claim['error_budget']['unit']
                        or certificate['quantity']!=claim['error_budget']['quantity']):
                    raise PhysicalModelBlocked('Excluded effect error budget uses a different quantity or unit')
                allocated+=budget
                witnesses=_artifact_bindings(certificate.get('raw_artifacts'),'Effect exclusion witness')
                for file,checksum in witnesses.items():
                    if file==row['file']:
                        raise EvaluationError('Effect exclusion cannot use itself as raw witness')
                    if raw.get(file)!=checksum:
                        raise PhysicalModelBlocked('Effect exclusion raw witness missing from qualification: '+effect)
                    if sha256(trusted_path(root,file))!=checksum:
                        raise EvaluationError('Effect exclusion raw witness hash mismatch: '+effect)
        if allocated>claim['error_budget']['maximum_absolute_error']:
            raise PhysicalModelBlocked('Cumulative excluded-effect error allocations exceed claim budget')


def contract_digest(contract):
    return hashlib.sha256(json.dumps(contract,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def qualification_conditions_digest(contract):
    return contract_digest({k:v for k,v in contract.items() if k not in {'qualification','extractor'}})


def validate_manufacturing_parameter_record(data, root, required_parameters=None):
    """Separate authored design conditions from a claim about fabricated boards."""
    basis = data.get('manufacturing_basis')
    if not isinstance(basis, dict) or basis.get('status') != 'QUALIFIED':
        raise PhysicalModelBlocked('Manufacturing parameter provenance is not qualified')
    if basis.get('claim_scope') == 'AUTHORED_DESIGN_CONDITIONS':
        if not basis.get('profile_id') or not basis.get('declared_assumptions'):
            raise PhysicalModelBlocked('Authored parameter conditions need a named profile and explicit assumptions')
    else:
        if basis.get('evidence_class') not in {'FAB_STACKUP_DRAWING', 'ORDER_ACKNOWLEDGEMENT', 'FAB_COUPON_REPORT'}:
            raise PhysicalModelBlocked('Public capability/nominal sources cannot establish the manufactured stackup')
        if not (basis.get('board_revision') or basis.get('order_id')):
            raise PhysicalModelBlocked('Manufacturing evidence is not bound to a board revision or fabrication order')
    required = MANUFACTURING_PARAMETERS if required_parameters is None else set(required_parameters)
    covered = set(basis.get('covered_parameters') or [])
    if not required <= covered:
        raise PhysicalModelBlocked('Manufacturing evidence omits parameters: ' + ','.join(sorted(required - covered)))
    evidence = basis.get('evidence')
    if not isinstance(evidence, list) or not evidence:
        raise PhysicalModelBlocked('Manufacturing provenance has no source documents')
    for row in evidence:
        if not isinstance(row, dict) or not row.get('file') or not row.get('sha256'):
            raise PhysicalModelBlocked('Manufacturing provenance source is not hash-bound')
        if sha256(trusted_path(root, row['file'])) != row['sha256']:
            raise EvaluationError('Manufacturing source hash mismatch')


def validate_claim_decks(dependencies, contract, spec, root):
    """Check actual trusted bytes and directly supported operating controls.

    A declared TRAN bandwidth still needs independent physical qualification;
    parsing a timestep cannot establish a waveform's spectral error bound.
    """
    from spice import validate_simulation_numerics, numeric, clean_lines
    for claim in dependencies['claims']:
        for file,checksum in claim['model_bindings'].items():
            path=trusted_path(root,file)
            if sha256(path)!=checksum:
                raise PhysicalModelBlocked('Performance device-model definition is stale: '+file)
            for line in clean_lines(path.read_text(encoding='utf-8')):
                if re.match(r'^\.(?:tran|ac|dc|op|options|temp|control|include|inc|lib|alter|step)\b',line,re.I):
                    raise PhysicalModelBlocked('Scoped device-model files must contain model definitions only: '+file)
        domain=claim['domain']
        temperature=contract.get('copper',{}).get('temperature_c')
        if (type(temperature) not in (int,float) or not math.isfinite(temperature)
                or not domain['temperature_min_c']<=temperature<=domain['temperature_max_c']):
            raise PhysicalModelBlocked('Physical copper temperature is outside the qualified performance domain')
        for cid in claim['case_ids']:
            case=next(c for c in spec['cases'] if c['id']==cid)
            deck_path=trusted_path(root,case['deck'])
            if sha256(deck_path)!=claim['case_bindings'][cid]['deck_sha256']:
                raise PhysicalModelBlocked('Performance claim deck definition is stale: '+cid)
            deck=deck_path.read_text(encoding='utf-8')
            temperatures=[]
            for line in clean_lines(deck):
                if re.match(r'^\.(?:control|alter|step|lib)\b',line,re.I):
                    raise PhysicalModelBlocked('Scoped deck uses unsupported operating-control indirection: '+cid)
                if re.match(r'^\.(?:include|inc)\b',line,re.I) and not re.fullmatch(r'\.(?:include|inc)\s+"\{\{DUT\}\}"',line,re.I):
                    raise PhysicalModelBlocked('Scoped deck has an unbound include: '+cid)
                if re.match(r'^\.options\b',line,re.I) and re.search(r'\b(?:temp|tnom)\s*=',line,re.I):
                    raise PhysicalModelBlocked('Scoped deck must declare operating temperature through .temp: '+cid)
                if re.match(r'^\.temp\b',line,re.I):
                    try:temperatures.extend(numeric(v) for v in line.split()[1:])
                    except ValueError as exc:raise EvaluationError('Scoped deck temperature must be numeric') from exc
            if (len(temperatures)!=1 or temperatures[0]!=temperature
                    or not domain['temperature_min_c']<=temperatures[0]<=domain['temperature_max_c']):
                raise PhysicalModelBlocked('Scoped deck requires one explicit temperature matching the copper model: '+cid)
            controls=validate_simulation_numerics(deck)
            expected={'DC':{'dc','op'},'AC':{'ac'},'TRAN':{'tran'}}[domain['analysis']]
            if not controls['analyses'] or not set(controls['analyses'])<=expected:
                raise PhysicalModelBlocked('Performance domain does not cover actual deck analyses: '+cid)
            for row in controls['controls']:
                if row['directive']=='ac':
                    fields=row['text'].split()
                    if len(fields)!=5 or fields[1].lower() not in {'dec','oct','lin'}:
                        raise EvaluationError('AC sweep must have explicit frequency endpoints')
                    try:low,high=numeric(fields[3]),numeric(fields[4]);points=int(fields[2])
                    except ValueError as exc:raise EvaluationError('AC sweep endpoints and point count must be numeric') from exc
                    if points<=0 or not domain['frequency_min_hz']<=low<high<=domain['frequency_max_hz']:
                        raise PhysicalModelBlocked('Actual AC sweep exceeds qualified performance domain: '+cid)


def validate_physical_contract(contract,root,spec=None):
    dependencies=performance_dependencies(contract,spec)
    if contract.get('schema')!='pcb-physical-v1': raise EvaluationError('Unsupported physical contract')
    if dependencies['mode']=='EXPLICIT_CLAIMS':
        if spec is None:raise PhysicalModelBlocked('Scoped physical validation requires actual circuit cases')
        validate_claim_decks(dependencies,contract,spec,root)
    provenance=contract.get('parameter_sources')
    if provenance:
        source=trusted_path(root,provenance['file'])
        if sha256(source)!=provenance.get('sha256'): raise EvaluationError('Physical parameter source record changed')
    qualification=contract.get('qualification',{})
    approximate=(contract.get('parasitic_model') or {}).get('mode') == 'ENGINEERING_APPROXIMATION'
    if approximate:
        profile=contract.get('nominal_profile',{})
        required=('copper_thickness_mm','dielectric_core_thickness_mm','dielectric_epsilon_r','conductivity_s_per_m')
        if any(not isinstance(profile.get(key),(int,float)) or not math.isfinite(profile[key]) or profile[key] <= 0 for key in required):
            raise PhysicalModelBlocked('Engineering approximation needs finite nominal physical parameters')
        return None
    if qualification.get('status')!='QUALIFIED':
        raise PhysicalModelBlocked('Physical parameters/model qualification have not been supplied')
    records=qualification.get('records',{})
    required={'parameter provenance','model effect boundaries','independent geometry qualification','segmentation convergence','stable probe parity'}
    if not required<=records.keys(): raise PhysicalModelBlocked('Missing physical-model qualification records')
    extractor=contract.get('extractor')
    if not isinstance(extractor,dict) or not extractor.get('worker'):
        raise PhysicalModelBlocked('Qualified geometry extractor is not configured')
    worker=trusted_path(root,extractor['worker'])
    if sha256(worker)!=extractor.get('sha256'): raise EvaluationError('Extractor implementation hash mismatch')
    for record in extractor.get('resources',[]):
        if sha256(trusted_path(root,record['file']))!=record.get('sha256'):
            raise EvaluationError('Extractor dependency hash mismatch: '+record['file'])
    for name in required:
        record=records[name]
        path=trusted_path(root,record['file'])
        if sha256(path)!=record['sha256']: raise EvaluationError('Model qualification record hash mismatch: '+name)
        data=json.loads(path.read_text(encoding='utf-8'))
        if data.get('schema')!='pcb-model-qualification-v1' or data.get('category')!=name or data.get('status')!='PASS':
            raise PhysicalModelBlocked('Invalid/incomplete physical-model qualification: '+name)
        if name == 'parameter provenance':
            validate_manufacturing_parameter_record(data, root, dependencies['required_parameters'])
        if name == 'model effect boundaries':
            validate_effect_boundaries(data,contract,root)
        if data.get('conditions_sha256')!=qualification_conditions_digest(contract) or data.get('extractor_sha256')!=extractor['sha256']:
            raise PhysicalModelBlocked('Stale physical conditions/extractor qualification: '+name)
        if not data.get('raw_artifacts') or data['raw_artifacts']!=record.get('raw_artifacts'):
            raise PhysicalModelBlocked('Model qualification raw evidence is not declared in the contract: '+name)
        for raw in data['raw_artifacts']:
            if sha256(trusted_path(root,raw['file']))!=raw.get('sha256'):
                raise EvaluationError('Model qualification raw-artifact hash mismatch: '+name)
    return extractor


def validate_extracted_model(model,geometry,physical,spec,dependencies=None):
    if model.get('schema')!='pcb-parasitics-v1' or model.get('units')!='SI':
        raise EvaluationError('Unsupported extracted model or units')
    if model.get('filled_board_sha256')!=geometry['filled_board_sha256']:
        raise EvaluationError('Parasitics do not belong to this refilled candidate')
    if model.get('physical_contract_sha256')!=contract_digest(physical):
        raise EvaluationError('Parasitics use different physical conditions')
    dependencies=dependencies or performance_dependencies(physical,spec)
    required_effects=set(dependencies['required_effects'])
    unsupported=model.get('unsupported_required_effects',[])
    if not isinstance(unsupported,list) or any(not isinstance(e,str) for e in unsupported):
        raise EvaluationError('Unsupported physical effects must be a list of effect IDs')
    unsupported=set(unsupported)
    if unsupported & required_effects or unsupported-REQUIRED_PHYSICAL_EFFECTS:
        raise PhysicalModelBlocked('Required physical effects not covered by extractor')
    effect_coverage=model.get('effect_coverage')
    if not isinstance(effect_coverage,dict):
        raise PhysicalModelBlocked('Extractor did not declare per-effect qualification coverage')
    if dependencies['mode']=='EXPLICIT_CLAIMS':
        if model.get('performance_dependencies_sha256')!=contract_digest(dependencies):
            raise PhysicalModelBlocked('Extracted model does not bind current performance claims')
    missing_effects=required_effects-effect_coverage.keys()
    if missing_effects:
        raise PhysicalModelBlocked('Extractor omitted required physical effects: '+','.join(sorted(missing_effects)))
    accepted_effect_status={'QUALIFIED'}
    if dependencies['mode']=='APPROXIMATE': accepted_effect_status.add('APPROXIMATE')
    unqualified_effects=sorted(effect for effect in required_effects
                               if not isinstance(effect_coverage[effect],dict)
                               or effect_coverage[effect].get('status') not in accepted_effect_status
                               or not effect_coverage[effect].get('evidence'))
    if unqualified_effects:
        raise PhysicalModelBlocked('Extractor has unqualified physical effects: '+','.join(unqualified_effects))
    geometry_ids={obj.get('id') for obj in geometry.get('objects',[]) if obj.get('id')}
    coverage=model.get('object_coverage')
    if not isinstance(coverage,dict) or set(coverage)!=geometry_ids:
        raise PhysicalModelBlocked('Extracted model does not cover each actual copper object exactly once')
    # NC pads are still real physical contacts needed to bind device pins;
    # only conductive-net topology checks below exclude their unconnected net.
    ports={p['id']:p for p in geometry['ports'] if p.get('id')}
    bindings=model.get('port_nodes',{})
    if set(bindings)!=ports.keys(): raise EvaluationError('Physical port coverage mismatch')
    if any(not isinstance(n,str) or not NODE.fullmatch(n) for n in bindings.values()):
        raise EvaluationError('Invalid extracted node name')
    # Distinct physical terminals cannot be pre-shorted just because labels match.
    by_net=defaultdict(list)
    for pid,port in ports.items(): by_net[port['net']].append(pid)
    for net,pids in by_net.items():
        if len({bindings[p] for p in pids}) != len(pids):
            raise EvaluationError('Collapsed named-net physical terminals: '+net)
    if any(n=='0' for n in bindings.values()):
        raise EvaluationError('Use the external COM formal port, not ideal ground on PCB terminals')
    elements=model.get('elements')
    if not isinstance(elements,list) or not elements: raise EvaluationError('Empty extracted network')
    names=set(); conductive=defaultdict(set)
    for element in elements:
        name=element.get('name',''); kind=element.get('kind')
        if kind not in {'R','L','C'} or not IDENT.fullmatch(name) or name[0].upper()!=kind or name.lower() in names:
            raise EvaluationError('Invalid/duplicate parasitic element')
        if dependencies['mode']=='EXPLICIT_CLAIMS' and {'R':'dc_resistance','L':'inductance','C':'capacitance'}[kind] not in required_effects:
            raise PhysicalModelBlocked('Extracted network includes an effect outside qualified claim dependencies')
        names.add(name.lower())
        nodes=element.get('nodes',[]); value=element.get('value')
        if len(nodes)!=2 or nodes[0]==nodes[1] or any(not NODE.fullmatch(n) or n=='0' for n in nodes):
            raise EvaluationError('Invalid extracted branch terminals')
        if type(value) not in (int,float) or not math.isfinite(value) or value<=0:
            raise EvaluationError('Parasitic values must be positive finite SI values')
        if kind in {'R','L'}:
            conductive[nodes[0]].add(nodes[1]); conductive[nodes[1]].add(nodes[0])
    components={}; next_id=0
    for node in conductive:
        if node in components: continue
        queue=[node]; components[node]=next_id
        while queue:
            n=queue.pop()
            for other in conductive[n]:
                if other not in components: components[other]=next_id; queue.append(other)
        next_id+=1
    for net,pids in by_net.items():
        ids={components.get(bindings[pid],('isolated',bindings[pid])) for pid in pids}
        if len(ids)>1: raise EvaluationError('Extractor lost copper connectivity on '+net)
    net_component={}
    for net,pids in by_net.items():
        c=components.get(bindings[pids[0]],('isolated',bindings[pids[0]]))
        if c in net_component and net_component[c]!=net:
            raise EvaluationError('Extractor shorted distinct PCB nets')
        net_component[c]=net
    numerical=model.get('numerical_validity',{})
    if (not model.get('model_scope') or not numerical.get('passed')
            or numerical.get('status')!='PASS' or not numerical.get('raw_artifacts')
            or not numerical.get('convergence',{}).get('status')=='PASS'):
        raise PhysicalModelBlocked('Extracted model lacks numerical/physical validity evidence')
    inductors={e['name']:e for e in elements if e['kind']=='L'}
    mutuals=model.get('mutual_inductors',[])
    if mutuals and 'mutual_inductance' not in required_effects:
        raise PhysicalModelBlocked('Extracted network includes mutual inductance outside qualified claim dependencies')
    if mutuals:
        import numpy as np
        order=sorted(inductors); idx={name:i for i,name in enumerate(order)}
        matrix=np.diag([inductors[name]['value'] for name in order]); seen=set()
        for mutual in mutuals:
            pair=mutual.get('inductors',[]); coefficient=mutual.get('coupling')
            if len(pair)!=2 or pair[0]==pair[1] or not set(pair)<=inductors.keys(): raise EvaluationError('Invalid mutual-inductor references')
            key=tuple(sorted(pair))
            if key in seen: raise EvaluationError('Duplicate mutual-inductor pair')
            seen.add(key)
            if type(coefficient) not in (int,float) or not math.isfinite(coefficient) or abs(coefficient)>1:
                raise EvaluationError('Invalid magnetic coupling coefficient')
            a,b=map(idx.get,pair); value=coefficient*math.sqrt(matrix[a,a]*matrix[b,b])
            matrix[a,b]=matrix[b,a]=value
        if np.linalg.eigvalsh(matrix).min() < -max(1e-24,float(matrix.diagonal().max())*1e-10):
            raise EvaluationError('Non-passive inductance matrix')
    return ports


def extract_layout_parasitics(ctx,geometry,work,dependencies=None,scope_id='legacy_full'):
    physical=ctx.pcb['physical_contract']
    dependencies=dependencies or performance_dependencies(physical,ctx.spec)
    prefix='execution/'+re.sub(r'[^A-Za-z0-9_.-]','_',scope_id)
    ctx.evidence.write(prefix+'/performance-dependencies.json',dict(dependencies,
        sha256=contract_digest(dependencies),
        scope='Trusted requirements and qualified-boundary bindings; not evidence that qualification passed.'))
    dc_measurements=dc_transfer_cases(ctx.pcb.get('engineering',{}).get('rules',[]))
    request=dict(geometry=str(ctx.evidence.path('native/copper.json')),physical_contract=physical,
                 required_ports=geometry['ports'],external_ports=ctx.pcb.get('ports',{}),dc_measurements=dc_measurements,
                 performance_dependencies=dependencies,output=str(work/'parasitics.json'))
    path=work/'request.json'; path.write_text(json.dumps(request,indent=2),encoding='utf-8')
    configured=physical.get('extractor') or {}
    if physical.get('qualification',{}).get('status')=='QUALIFIED' and configured.get('worker'):
        extractor=validate_physical_contract(physical,ctx.root,ctx.spec)
        worker=trusted_path(ctx.root,extractor['worker'])
    else:
        worker=Path(__file__).with_name('distributed_rlc_worker.py')
        extractor={'timeout_seconds':180}
    import os
    parasitics_python=os.environ.get('PARASITICS_PYTHON') or sys.executable
    proc=command([parasitics_python,str(worker),str(path)],work,extractor.get('timeout_seconds',180))
    if proc.returncode or not (work/'parasitics.json').is_file(): raise EvaluationError('Physical extractor did not finish')
    model=json.loads((work/'parasitics.json').read_text(encoding='utf-8'))
    # A worker may complete a deterministic geometry audit while remaining
    # unqualified for acceptance. Preserve that distinction as BLOCKED rather
    # than turning a diagnostic payload into a candidate PASS or evaluator
    # error. The worker output is retained as evidence by RunEvidence.
    if model.get('status')=='BLOCKED':
        ctx.evidence.write('extraction/coverage.json',model.get('coverage',[]))
        if model.get('dc_transfer_diagnostics'):
            ctx.evidence.write('extraction/dc-transfer-diagnostics.json',model['dc_transfer_diagnostics'])
        raise PhysicalModelBlocked(model.get('blocking_reason','Physical extractor is not qualified for acceptance'))
    validate_physical_contract(physical,ctx.root,ctx.spec)
    validate_extracted_model(model,geometry,physical,ctx.spec,dependencies)
    return model


def dc_transfer_cases(rules):
    """Bind authored DC transfer rules to unique physical endpoint cases."""
    cases={}
    for rule in rules:
        if rule.get('method') not in {'check_dc_path_drop','check_current_path_bottlenecks'}:
            continue
        objects=rule.get('objects',{})
        if not all(isinstance(objects.get(end),dict) for end in ('source','sink')):
            continue
        parameters=rule.get('parameters',{})
        case=dict(id=rule['id'],net=objects.get('net'),source=objects['source'],sink=objects['sink'],
            current_a=parameters.get('current_a',1.0),refinement_levels=parameters.get('refinement_levels',3),
            relative_tolerance=parameters.get('relative_tolerance',0.02),max_triangles=parameters.get('max_triangles',120000),
            adaptive_refinement=parameters.get('adaptive_refinement',True))
        key=json.dumps({k:v for k,v in case.items() if k!='id'},sort_keys=True,separators=(',',':'))
        if key not in cases:
            cases[key]=dict(case,rule_ids=[])
        cases[key]['rule_ids'].append(rule['id'])
    return list(cases.values())


def stabilize_floating_interconnect(source, spec):
    """Anchor only disconnected interconnect islands with a 1T-ohm tie."""
    adjacency={}
    for line in source.splitlines():
        fields=line.split()
        if not fields or fields[0].startswith(('.', '*')):continue
        kind=fields[0][0].upper()
        if kind=='C':continue
        if kind=='X':nodes=[v for v in fields[1:-1] if '='not in v]
        elif kind in 'RL DQM'.replace(' ',''):nodes=fields[1:1+{'R':2,'L':2,'D':2,'Q':3,'M':4}[kind]]
        else:continue
        for node in nodes:
            adjacency.setdefault(node,set()).update(nodes)
    anchors=set(spec['dut']['pins'])|{'0'}
    reached=set();groups=[]
    for start in sorted(adjacency):
        if start in reached:continue
        seen={start};stack=[start]
        while stack:
            node=stack.pop()
            for other in adjacency[node]-seen:seen.add(other);stack.append(other)
        reached.update(seen)
        if not seen&anchors:groups.append(sorted(seen)[0])
    count=sum(line.startswith('R_NUMERIC_STABILIZER_')for line in source.splitlines())
    additions=[f'R_NUMERIC_STABILIZER_{count+i:04d} {node} COM 1e12'for i,node in enumerate(groups)]
    lines=[]
    for line in source.splitlines():
        if line.lower().startswith('.ends'):lines.extend(additions)
        lines.append(line)
    return '\n'.join(lines)+'\n'


def assemble_layout_netlist(components,spec,geometry,model,dependencies=None):
    pcb=spec['pcb']; ports=validate_extracted_model(model,geometry,pcb['physical_contract'],spec,dependencies)
    approximate=(dependencies or {}).get('mode')=='APPROXIMATE'
    by_pin=defaultdict(list)
    for pid,p in ports.items(): by_pin[(p['reference'],p['pad'])].append(pid)
    bindings=model['port_nodes']; rename={}
    for name,pin in pcb['ports'].items():
        pids=by_pin.get(tuple(pin),[])
        if len(pids)!=1:
            if not (approximate and pids):
                raise PhysicalModelBlocked('External repeated-pad contact model must be qualified')
            pids=sorted(pids)
        node=bindings[pids[0]]
        if node in rename: raise EvaluationError('External circuit ports collapsed by extractor')
        rename[node]=name
    def physical_node(ref,pin):
        pids=by_pin.get((ref,pin),[])
        if len(pids)!=1:
            if approximate and pids:
                # Benchmark approximation: repeated package pads for one
                # logical pin are reduced deterministically to the first
                # physical contact.  The PCB copper branches remain explicit;
                # package spreading/contact qualification is outside scope.
                return rename.get(bindings[sorted(pids)[0]],bindings[sorted(pids)[0]])
            raise PhysicalModelBlocked(f'{ref}.{pin}: repeated/absent physical contact needs a qualified package contact model')
        node=bindings[pids[0]]
        return rename.get(node,node)
    lines=['.subckt '+spec['dut']['name']+' '+' '.join(spec['dut']['pins'])]
    for ref,mapping in sorted(pcb['devices'].items()):
        kind=mapping['kind']; nodes=[physical_node(ref,pin) for pin in mapping['pins']]
        if kind in {'R','L','C'}: tail=passive_value(components[ref]['value'],kind)
        else:
            tail=mapping['model']
            for name,value in mapping.get('parameters',{}).items(): tail+=' '+name+'='+str(value)
        lines.append(kind+'_'+ref+' '+' '.join(nodes)+' '+tail)
    for element in model['elements']:
        lines.append(element['kind']+'_PCB_'+element['name']+' '+' '.join(rename.get(n,n) for n in element['nodes'])+' '+format(element['value'],'.16g'))
    for i,mutual in enumerate(model.get('mutual_inductors',[])):
        a,b=mutual['inductors']
        lines.append('K_PCB_'+str(i)+' L_PCB_'+a+' L_PCB_'+b+' '+format(mutual['coupling'],'.16g'))
    # Stable aliases point to a nominated actual component terminal, never an
    # ideal merger of every pad with the same net name.
    probes={}
    for net,alias in pcb['probe_aliases'].items():
        matches=sorted((p['reference'],p['pad'],pid) for pid,p in ports.items() if p['net']==net)
        if not matches: continue
        ref,pin,pid=matches[0]; node=physical_node(ref,pin)
        probes[alias]=dict(reference=ref,pad=pin,physical_port_id=pid,node=node)
    lines.append('.ends '+spec['dut']['name'])
    return stabilize_floating_interconnect('\n'.join(lines)+'\n',spec),probes


def _ideal_node_map(model, geometry, pcb):
    ports = {p['id']: p for p in geometry.get('ports', []) if p.get('id')}
    external = {tuple(pin): name for name, pin in pcb.get('ports', {}).items()}
    external_nets = {p['net']: external[(p['reference'], str(p['pad']))]
                     for p in ports.values()
                     if (p['reference'], str(p['pad'])) in external}
    mapping = {}
    for pid, p in ports.items():
        node = model.get('port_nodes', {}).get(pid)
        if node:
            mapping[node] = external_nets.get(p['net'], 'pcb_net_' + p['net'].encode('utf-8').hex())
    # Assembled external terminals use the public DUT names.
    for name in external.values():
        mapping[name] = name
    return mapping


def _ideal_layout_netlist(source, model, spec, geometry, pcb):
    """Collapse PCB interconnect for the ideal circuit comparison only."""
    mapping = _ideal_node_map(model, geometry, pcb)
    lines = []
    for line in source.splitlines():
        fields = line.split()
        if fields and fields[0].startswith(('R_PCB_', 'L_PCB_', 'C_PCB_', 'K_PCB_')):
            continue
        lines.append(re.sub(r'[A-Za-z_][A-Za-z0-9_]*',
                            lambda match: mapping.get(match.group(), match.group()), line))
    return '\n'.join(lines) + '\n'


def _compare_measurements(parasitic, ideal, policy=None, measurement_ranges=None):
    """Report effects relative to a finite two-sided acceptance interval."""
    policy=policy or {}
    fraction=float(policy.get('minimum_acceptance_span_fraction',.01))
    absolute_floor=float(policy.get('minimum_meaningful_absolute_delta',1e-9))
    if not math.isfinite(fraction) or fraction<=0 or not math.isfinite(absolute_floor) or absolute_floor<0:
        raise EvaluationError('Invalid impact reporting thresholds')
    rows={};observed=False;witness_count=0
    for case_id,values in (parasitic or {}).items():
        baseline=(ideal or {}).get(case_id,{})
        case_rows={}
        for name,value in values.items():
            base=baseline.get(name)
            span=(measurement_ranges or {}).get(case_id,{}).get(name)
            normalized=isinstance(span,(int,float)) and math.isfinite(span) and span>0 and name.lower()!='finished'
            valid=isinstance(base,(int,float)) and math.isfinite(base) and math.isfinite(value)
            delta=value-base if valid else None
            band_fraction=abs(delta)/span if valid and normalized else None
            meaningful=bool(band_fraction is not None and band_fraction>=fraction and abs(delta)>=absolute_floor)
            witness_count+=int(meaningful);observed=observed or meaningful
            case_rows[name]=dict(parasitic=value,ideal=base if valid else None,
                absolute_delta=delta,relative_delta=delta/max(abs(base),1e-12) if valid else None,
                acceptance_span=span if normalized else None,
                delta_fraction_of_acceptance_span=band_fraction,
                numerical_delta=bool(valid and abs(delta)>max(1e-12,abs(base)*1e-9)),
                meaningful_delta=meaningful,
                impact_status=('MEASUREMENT_UNAVAILABLE' if not valid else
                    'NOT_NORMALIZED' if not normalized else 'OBSERVABLE_EFFECT' if meaningful else 'LOW_SENSITIVITY'))
        rows[case_id]=case_rows
    return dict(status='OBSERVABLE_EFFECT' if observed else 'LOW_SENSITIVITY',observed=observed,
        cases=rows,witness_count=witness_count,
        policy=dict(minimum_acceptance_span_fraction=fraction,minimum_meaningful_absolute_delta=absolute_floor),
        criterion='abs(delta)/acceptance_span >= 0.01 AND abs(delta) >= absolute_floor; finite two-sided intervals only',
        scoring_role='comparison evidence only; functional and structural bounds determine acceptance')


def validate_layout_netlist(source,spec):
    lines=source.splitlines(); mutuals=[]; ordinary=[]; inductors=set()
    for line in lines:
        if line.startswith('K_PCB_'): mutuals.append(line)
        else: ordinary.append(line)
        if line.startswith('L_PCB_'): inductors.add(line.split()[0])
    validate_netlist('\n'.join(ordinary),spec)
    for line in mutuals:
        fields=line.split()
        if len(fields)!=4 or fields[1] not in inductors or fields[2] not in inductors:
            raise EvaluationError('Invalid assembled magnetic coupling')
        if not -1<=float(fields[3])<=1: raise EvaluationError('Invalid assembled coupling coefficient')
    return source


def evaluate_layout(source,probes,model,ctx,work,case_id,dependencies=None,operating_hints=None):
    expanded=copy.deepcopy(ctx.spec)
    selected=[case for case in expanded['cases'] if case['id']==case_id]
    if len(selected)!=1: raise EvaluationError('Requested SPICE case is not uniquely defined: '+case_id)
    expanded['cases']=selected
    expanded['dut']['allowed_elements']=sorted(set(expanded['dut']['allowed_elements'])|set('RCL'))
    expanded['dut']['max_devices']=len(ctx.pcb['devices'])+len(model['elements'])+sum(line.startswith('R_NUMERIC_STABILIZER_')for line in source.splitlines())
    # The ideal comparison runs in a nested `ideal-baseline` work directory;
    # create all parents so the second, zero-parasitic simulation has the same
    # trusted-input staging as the parasitic run.
    inputs=work/'trusted-inputs'; inputs.mkdir(parents=True, exist_ok=True)
    for meta in expanded.get('models',{}).values():
        destination=inputs/meta['file']; destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(trusted_path(ctx.root,meta['file']),destination)
    for case in expanded['cases']:
        deck=trusted_path(ctx.root,case['deck']).read_text(encoding='utf-8')
        for alias,probe in probes.items():
            deck=re.sub(r'(?<=\.)'+re.escape(alias)+r'(?![A-Za-z0-9_])',lambda m:probe['node'],deck,flags=re.I)
        # `pcb_node_*` names are the deliberately generated physical-port
        # nodes in the assembled DUT and are therefore valid here.  Only an
        # alias that survived expansion is unresolved.
        if re.search(r'(?<![A-Za-z0-9_])(?:[A-Za-z0-9_]+\.)?pnode_[A-Za-z0-9_]+', deck, re.I):
            raise EvaluationError('Bench contains an unresolved physical measurement probe')
        if operating_hints:
            transient_op = expanded.get('numerical_controls', {}).get('transient_operating_point')
            # Transient operating-point initialization starts without Newton nodesets.
            hints = '' if transient_op else '\n'.join(
                '.nodeset v('+node+')='+format(value,'.12g')
                for node,value in sorted(operating_hints.items()))
            deck = deck.replace('.tran', hints+'\n.options itl1=1000 abstol=1e-10 itl4=500 gmin='+'1e-11'+'\n.tran')
        destination=inputs/case['deck']; destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_text(deck,encoding='utf-8')
    ctx.evidence.write('execution/'+case_id+'/expanded-spec.json',expanded)
    return evaluate(source,expanded,inputs,work/'cases',netlist_validator=validate_layout_netlist)


def _layout_case_bundle(ctx,group,case_id):
    geometry=json.loads(ctx.evidence.path('native/copper.json').read_text(encoding='utf-8'))
    scope=group['id']; safe=re.sub(r'[^A-Za-z0-9_.-]','_',scope)
    extraction_key='layout_extract_'+safe
    def extract():
        with ctx.evidence.stage('execution/'+safe+'/extraction') as work:
            model=extract_layout_parasitics(ctx,geometry,work,group['dependencies'],scope)
            source,probes=assemble_layout_netlist(ctx.native()['components'],ctx.spec,geometry,model,group['dependencies'])
            (work/'layout.spi').write_text(source,encoding='utf-8')
            artifact=ctx.evidence.write_text('execution/'+safe+'/layout.spi',source)
            model_artifact=ctx.evidence.write('execution/'+safe+'/parasitics.json',model)
            elements=model.get('elements',[])
            impact={
                'schema':'pcb-parasitic-impact-v1',
                'model_status':model.get('model_status','QUALIFIED'),
                'model_hash':hashlib.sha256(json.dumps(model,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                'element_counts':{k:sum(1 for e in elements if e.get('kind')==k) for k in ('R','L','C')},
                'net_metrics':model.get('net_metrics',{}),
                'frequency_scope':model.get('frequency_scope'),
                'approximation_error_fraction':{
                    'min':min((float(e.get('approximation_error_fraction',0.0)) for e in elements),default=0.0),
                    'max':max((float(e.get('approximation_error_fraction',0.0)) for e in elements),default=0.0)},
                'ideal_baseline_available':False,
                'impact_statement':'Extraction-stage artifact records the geometry model; each simulation case writes an ideal-vs-parasitic comparison artifact after both decks run.',
                'lumped_reduction':model.get('model_conditions',{}).get('inductance_distribution'),
                'capacitance_area_basis':sorted({v.get('capacitance_basis') for v in model.get('net_metrics',{}).values() if isinstance(v,dict) and v.get('capacitance_basis')}),
                'excluded_effects':model.get('model_conditions',{}).get('excluded_effects',[])}
            impact_artifact=ctx.evidence.write('execution/'+safe+'/parasitic-impact.json',impact)
            boundary_artifact=ctx.evidence.write('execution/'+safe+'/parasitic-boundary.json',{
                'schema':'pcb-parasitic-boundary-v1',
                'model_status':model.get('model_status','QUALIFIED'),
                'qualification_claim':'BENCHMARK_ENGINEERING_APPROXIMATION',
                'manufacturing_qualification':'NOT_CLAIMED',
                'frequency_scope':model.get('frequency_scope'),
                'excluded_effects':model.get('model_conditions',{}).get('excluded_effects',[]),
                'notes':['Nominal stackup and geometry formulas are deterministic.',
                         'Mutual coupling, dielectric loss, roughness, package contact, thermal limits and full-board reduction are outside this benchmark model.']})
            probe_artifact=ctx.evidence.write('execution/'+safe+'/probes.json',probes)
            return dict(model=model,source=source,probes=probes,netlist_artifact=artifact,
                        model_artifact=model_artifact,impact_artifact=impact_artifact,
                        boundary_artifact=boundary_artifact,probe_artifact=probe_artifact)
    extracted=ctx.once(extraction_key,extract)
    case_key='layout_case_'+safe+'_'+re.sub(r'[^A-Za-z0-9_.-]','_',case_id)
    def simulate():
        with ctx.evidence.stage('execution/'+safe+'/simulation/'+case_id) as work:
            # Run the same case against a zero-parasitic reference built from
            # the same physical terminals.  This is what makes the benchmark
            # effect observable instead of merely proving that R/L/C lines
            # exist in the deck.
            ideal_source=_ideal_layout_netlist(extracted['source'], extracted['model'],
                                               ctx.spec, geometry, ctx.pcb)
            ideal_nodes = _ideal_node_map(extracted['model'], geometry, ctx.pcb)
            ideal_probes = {alias: dict(probe, node=ideal_nodes.get(probe['node'], probe['node']))
                            for alias, probe in extracted['probes'].items()}
            ideal_checks,ideal_measurements,ideal_failures=evaluate_layout(
                ideal_source, ideal_probes, extracted['model'], ctx,
                work/'ideal-baseline', case_id, group['dependencies'])
            # Use the ideal comparison of this submitted circuit to choose the
            # normal operating branch. No reference-board results are loaded.
            command_log=work/'ideal-baseline'/'cases'/case_id/'commands.jsonl'
            command_rows=[json.loads(line) for line in command_log.read_text().splitlines() if line.strip()]
            raw=command_rows[-1].get('stdout','');values={}
            for line in raw.splitlines():
                match=re.fullmatch(r'\s*(xdut\.[A-Za-z0-9_.]+)\s+([-+0-9.eE]+)\s*',line)
                if match:
                    value=float(match[2])
                    if math.isfinite(value):values[match[1].lower()]=value
            hints={key:value for key,value in values.items() if key.startswith('xdut.')}
            external={tuple(pin):name.lower() for name,pin in ctx.pcb['ports'].items()}
            external_nets={p['net']:external[(p['reference'],p['pad'])]
                           for p in geometry['ports'] if (p['reference'],p['pad']) in external}
            for port in geometry['ports']:
                hub='pcb_net_'+port['net'].encode().hex()
                key=external_nets.get(port['net'],'xdut.'+hub)
                value=values.get(key)
                if value is None:continue
                node=extracted['model']['port_nodes'].get(port['id'])
                if node:hints['xdut.'+node.lower()]=value
                hints['xdut.'+hub]=value
            ctx.evidence.write('execution/'+safe+'/simulation/'+case_id+'/operating-point-hints.json',
                dict(source='same_candidate_same_case_ideal_operating_point',
                     method='transient_operating_point' if ctx.spec.get('numerical_controls', {}).get('transient_operating_point') else 'nodeset_Newton_hints_only',
                     imposed_initial_conditions=False,netlist_modified=False,
                     hints={} if ctx.spec.get('numerical_controls', {}).get('transient_operating_point') else hints))
            checks,measurements,failures=evaluate_layout(extracted['source'],extracted['probes'],extracted['model'],ctx,
                work,case_id,group['dependencies'],operating_hints=hints)

            impact_policy=(ctx.pcb['physical_contract'].get('parasitic_model') or {}).get('benchmark_impact',{})
            selected_case=next(c for c in ctx.spec['cases'] if c['id']==case_id)
            ranges={case_id:{name:(bounds['max']-bounds['min'] if 'min' in bounds and 'max' in bounds else None)
                             for name,bounds in selected_case.get('measures',{}).items()}}
            impact=_compare_measurements(measurements,ideal_measurements,impact_policy,ranges)
            impact['case_id']=case_id
            impact['model_status']=extracted['model'].get('model_status','QUALIFIED')
            impact['ideal_netlist_sha256']=hashlib.sha256(ideal_source.encode()).hexdigest()
            impact['parasitic_netlist_sha256']=hashlib.sha256(extracted['source'].encode()).hexdigest()
            impact_artifact=ctx.evidence.write('execution/'+safe+'/simulation/'+case_id+'/ideal-vs-parasitic.json',impact)
            numeric_path=work/'cases'/'numerical-validity.json'
            if not numeric_path.is_file(): raise EvaluationError('Simulation numerical-validity record was not produced')
            result=ctx.evidence.write('execution/'+safe+'/simulation/'+case_id+'/results.json',dict(checks=checks,measurements=measurements,failures=failures))
            numeric=ctx.evidence.write('execution/'+safe+'/simulation/'+case_id+'/numerical-validity.json',json.loads(numeric_path.read_text(encoding='utf-8')))
            receipt=ctx.evidence.write('execution/'+safe+'/simulation/'+case_id+'/execution-binding.json',dict(
                schema='pcb-performance-execution-binding-v1',claim_id=group['id'],case_id=case_id,
                model_status=extracted['model'].get('model_status','QUALIFIED'),
                parasitic_model_hash=hashlib.sha256(json.dumps(extracted['model'],sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                performance_dependencies_sha256=contract_digest(group['dependencies']),
                netlist_sha256=hashlib.sha256(extracted['source'].encode()).hexdigest(),
                expanded_spec='execution/'+case_id+'/expanded-spec.json',result=result,numerical_validity=numeric,
                ideal_baseline_invoked=True,impact_artifact=impact_artifact,impact_status=impact['status'],
                impact_observed=impact['observed']))
            return dict(checks=checks,measurements=measurements,failures=failures,artifact=result,numeric_artifact=numeric,
                        impact_artifact=impact_artifact,impact=impact,execution_binding=receipt)
    simulated=ctx.once(case_key,simulate)
    return dict(**simulated,model=extracted['model'],source=extracted['source'],
                netlist_artifact=extracted['netlist_artifact'],
                model_artifact=extracted['model_artifact'],model_impact_artifact=extracted['impact_artifact'],
                boundary_artifact=extracted['boundary_artifact'],
                probe_artifact=extracted['probe_artifact'],
                dependency_artifact='execution/'+safe+'/performance-dependencies.json')


def _write_layout_execution_status(ctx,rule,group_id,case_id,*,status,reason=None,
                                   extraction_started=False,netlist_assembled=False,
                                   ngspice_invoked=False,artifacts=None,model_status=None,
                                   ideal_baseline_invoked=False,impact_observed=False,impact_witness_count=0):
    """Make each case's geometry-to-SPICE execution boundary explicit.

    In particular, a successful geometry diagnostic is not described as a
    layout-SPICE run when qualification prevents netlist assembly.  The
    append-only receipt is useful both to reviewers and to the three-class
    release evidence bundle.
    """
    safe_group=re.sub(r'[^A-Za-z0-9_.-]','_',str(group_id))
    safe_case=re.sub(r'[^A-Za-z0-9_.-]','_',str(case_id))
    pcb=getattr(ctx,'pcb',{}) or {}
    parasitic=(pcb.get('physical_contract',{}).get('parasitic_model') or {})
    benchmark_policy=parasitic.get('benchmark_impact') or {}
    benchmark_required=parasitic.get('release_profile')=='BENCHMARK_ENGINEERING'
    receipt=dict(schema='pcb-layout-spice-stage-receipt-v1',rule_id=rule['id'],
        case_id=case_id,scope_id=group_id,status=status,
        chain=dict(refilled_geometry=ctx.evidence.path('native/copper.json').is_file(),
            parasitic_extraction_started=bool(extraction_started),
            qualified_model_available=bool(netlist_assembled and model_status != 'ENGINEERING_APPROXIMATION'),
            model_available=bool(netlist_assembled),
            model_status=model_status or ('QUALIFIED' if netlist_assembled else 'NOT_AVAILABLE'),
            layout_netlist_assembled=bool(netlist_assembled),
            ngspice_invoked=bool(ngspice_invoked),
            measured=bool(ngspice_invoked),
            ideal_baseline_invoked=bool(ideal_baseline_invoked),
            impact_observed=bool(impact_observed),
            impact_witness_count=int(impact_witness_count),
            benchmark_impact_required=benchmark_required,
            benchmark_impact_policy=benchmark_policy),
        artifacts=list(artifacts or []))
    if reason:
        receipt['reason']=reason
    return ctx.evidence.write('execution/'+safe_group+'/'+safe_case+'/stage-receipt.json',receipt)


def record_layout_spice_dependency_block(rule,ctx,dependencies):
    """Persist why a layout simulation was skipped before its handler ran."""
    case_id=rule.get('parameters',{}).get('case_id','unknown')
    groups=performance_execution_groups(ctx.pcb['physical_contract'],ctx.spec)
    group=next((g for g in groups if rule['id'] in g['rule_ids'] and case_id in g['case_ids']),None)
    if group is None:
        group_id='unresolved'
        reason='DEPENDENCY_NOT_PASSED:'+json.dumps(dependencies,sort_keys=True)
    else:
        group_id=group['id']
        reason='DEPENDENCY_NOT_PASSED:'+json.dumps(dependencies,sort_keys=True)
    receipt=_write_layout_execution_status(ctx,rule,group_id,case_id,status='BLOCKED',reason=reason)
    return dict(status='BLOCKED',reason=reason,evidence=[receipt])


def run_layout_spice_cases(rule,ctx):
    try:
        case_id=rule['parameters']['case_id']
        groups=performance_execution_groups(ctx.pcb['physical_contract'],ctx.spec)
        group=next((g for g in groups if rule['id'] in g['rule_ids'] and case_id in g['case_ids']),None)
        if group is None: raise EvaluationError('SPICE rule has no unique trusted performance execution scope')
        bundle=_layout_case_bundle(ctx,group,case_id)
        checks={k:v for k,v in bundle['checks'].items() if k.startswith(case_id+'.')}
        if not checks: raise EvaluationError('No layout measurements for requested case '+case_id)
        failures={k:v for k,v in bundle['failures'].items() if k in checks}
        receipt=_write_layout_execution_status(ctx,rule,group['id'],case_id,status='SIMULATED',
            extraction_started=True,netlist_assembled=True,ngspice_invoked=True,
            artifacts=[bundle['artifact'],bundle['numeric_artifact'],bundle['impact_artifact'],bundle['netlist_artifact'],
                       bundle['probe_artifact'],bundle['dependency_artifact'],bundle['execution_binding'],
                       bundle['model_artifact'],bundle['model_impact_artifact'],bundle['boundary_artifact']],
            model_status=bundle['model'].get('model_status','QUALIFIED'),
                ideal_baseline_invoked=True,impact_observed=bundle['impact'].get('observed',False),
                impact_witness_count=bundle['impact'].get('witness_count',0))
        return dict(status='PASS' if all(checks.values()) else 'FAIL',
                    model_status=bundle['model'].get('model_status','QUALIFIED'),measurements=bundle['measurements'][case_id],
                    evidence=[bundle['artifact'],bundle['numeric_artifact'],bundle['impact_artifact'],bundle['netlist_artifact'],
                              bundle['model_artifact'],bundle['model_impact_artifact'],bundle['boundary_artifact'],bundle['probe_artifact'],
                              bundle['dependency_artifact'],bundle['execution_binding'],receipt],failures=failures)
    except PhysicalModelBlocked as exc:
        group_id=locals().get('group',{}).get('id','unresolved')
        case_id=locals().get('case_id','unknown')
        prefix='execution/'+re.sub(r'[^A-Za-z0-9_.-]','_',str(group_id))+'/'+re.sub(r'[^A-Za-z0-9_.-]','_',str(case_id))
        artifact=ctx.evidence.write(prefix+'/model-blocked.json',dict(reason=str(exc),physical_contract=ctx.pcb['physical_contract']))
        evidence=[artifact]
        extraction_prefix='execution/'+re.sub(r'[^A-Za-z0-9_.-]','_',str(group_id))+'/extraction'
        for relative in [extraction_prefix+'/parasitics.json',extraction_prefix+'/coverage.json',
                         extraction_prefix+'/request.json',extraction_prefix+'/performance-dependencies.json']:
            if ctx.evidence.path(relative).is_file(): evidence.append(relative)
        receipt=_write_layout_execution_status(ctx,rule,group_id,case_id,status='BLOCKED',reason=str(exc),
            extraction_started=any(ctx.evidence.path(extraction_prefix+'/'+name).is_file()
                                   for name in ('request.json','parasitics.json')),
            artifacts=evidence)
        evidence.append(receipt)
        return dict(status='BLOCKED',reason=str(exc),evidence=evidence)
