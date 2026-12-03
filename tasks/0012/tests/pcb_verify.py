"""Object-specific PCB evaluation with persistent, auditable rule outcomes."""
from __future__ import annotations
import json
import math
import os
from pathlib import Path
import shutil
import traceback

from evidence import RunEvidence
from ideal_circuit import circuit_from_board
import pcb_contract
import pcb_layout_policy
from rule_registry import execute_rules,load_rule_registry,aggregate_submission_rules
from spice import EvaluationError,InvalidSubmission,command,load_spec,trusted_path

HERE=Path(__file__).resolve().parent
RULES={'clearance_mm','track_width_mm','via_diameter_mm','drill_mm',
       'annular_width_mm','edge_clearance_mm','hole_clearance_mm'}


def isolated_kicad_config(work):
    config=work/'kicad-config'
    for version in ('9.0','10.0'):
        (config/version).mkdir(parents=True,exist_ok=True)
    return str(config)


def validate_pcb_spec(spec,root):
    pcb=spec.get('pcb')
    if not isinstance(pcb,dict): raise EvaluationError('Missing PCB contract')
    trusted_path(root,pcb['template'])
    if set(pcb['rules'])!=RULES or any(type(v) not in (int,float) or not math.isfinite(v) or v<=0 for v in pcb['rules'].values()):
        raise EvaluationError('Invalid manufacturing minima')
    if set(pcb['ports'])!=set(spec['dut']['pins']): raise EvaluationError('Incomplete circuit ports')
    if not pcb['devices'] or set(pcb['devices'])&set(pcb['non_simulated']):
        raise EvaluationError('Missing/ambiguous device roles')
    allowed_layers=pcb.get('placement_constraints',{}).get('allowed_component_layers',{})
    if not isinstance(allowed_layers,dict) or not set(allowed_layers)<=set(pcb['mechanical']['components']):
        raise EvaluationError('Invalid component side constraints')
    if any(not isinstance(v,list) or not v or not set(v)<={'F.Cu','B.Cu'} for v in allowed_layers.values()):
        raise EvaluationError('Invalid allowed component layers')
    pcb_contract.validate(pcb,root)
    pcb_layout_policy.validate(pcb,root)
    return pcb


class Context:
    def __init__(self,spec,root,candidate,evidence):
        self.spec=spec; self.pcb=spec['pcb']; self.root=root
        self.candidate=Path(candidate); self.evidence=evidence; self.cache={}

    def once(self,name,action):
        if name not in self.cache:
            try: self.cache[name]=(True,action())
            except Exception as exc: self.cache[name]=(False,exc)
        ok,value=self.cache[name]
        if not ok: raise value
        return value

    def native(self):
        def action():
            with self.evidence.stage('native') as work:
                path=self.candidate
                if path.suffix!='.kicad_pcb' or not path.is_file() or path.is_symlink():
                    return dict(status='INVALID',error='Submit a regular .kicad_pcb file')
                if path.stat().st_size>25_000_000:
                    return dict(status='INVALID',error='Candidate exceeds 25 MB')
                target=work/'candidate.kicad_pcb'; shutil.copyfile(path,target)
                template=work/'trusted.kicad_pcb'
                shutil.copyfile(trusted_path(self.root,self.pcb['template']),template)
                request=work/'request.json'
                request.write_text(json.dumps(dict(candidate=str(target),template=str(template),pcb=self.pcb,work=str(work))),encoding='utf-8')
                proc=command([os.environ.get('PCBNEW_PYTHON','/usr/bin/python3'),str(HERE/'pcb_native.py'),str(request)],work,360,
                             env_overrides={'KICAD_CONFIG_HOME':isolated_kicad_config(work)})
                report=work/'native.json'
                if not report.is_file(): raise EvaluationError('Native worker produced no report')
                data=json.loads(report.read_text(encoding='utf-8'))
                if proc.returncode or data['status']=='ERROR': raise EvaluationError(data.get('error','Native worker failed'))
                return data
        return self.once('native',action)

    def schematic(self):
        def action():
            with self.evidence.stage('schematic') as work:
                _,parity=pcb_contract.check_schematic(self.pcb,self.root,work,self.native()['components'],run_erc=False)
                self.evidence.write('schematic/parity.json',parity)
                return parity
        return self.once('schematic',action)

    def layout(self):
        def action():
            with self.evidence.stage('layout') as work:
                request=work/'request.json'; output=work/'layout.json'
                request.write_text(json.dumps(dict(candidate=str(self.evidence.path('native/candidate.kicad_pcb')),
                    pcb=self.pcb,work=str(work),output=str(output))),encoding='utf-8')
                failure=None
                try:
                    proc=command([os.environ.get('PCBNEW_PYTHON','/usr/bin/python3'),str(HERE/'pcb_layout.py'),str(request)],work,5400,
                        env_overrides={'KICAD_CONFIG_HOME':isolated_kicad_config(work)})
                except EvaluationError as exc:
                    # Preserve completed independent checks; missing work remains
                    # an evaluator error, never a successful or failed criterion.
                    failure=exc
                if not output.is_file():
                    if failure is not None:raise failure
                    raise EvaluationError('Layout worker produced no report')
                data=json.loads(output.read_text(encoding='utf-8'))
                if data['status']!='OK': raise EvaluationError(data.get('error','Layout worker failed'))
                if failure is not None:
                    for key in ('placement_consistency','reference_readability','routing_geometry','routing_redundancy','reference_plane_cleanup'):
                        if key not in data['criteria']:
                            data['criteria'][key]=dict(status='EVALUATOR_ERROR',reason=str(failure),error_type=type(failure).__name__)
                    self.evidence.write('layout/layout.json',data)
                elif proc.returncode: raise EvaluationError(data.get('error','Layout worker failed'))
                return data
        return self.once('layout',action)

    def mechanical(self):
        def action():
            with self.evidence.stage('mechanical') as work:
                shutil.copyfile(self.evidence.path('native/candidate.kicad_pcb'),work/'candidate.kicad_pcb')
                pcb_contract.check_mechanical(self.pcb,self.root,work,self.native())
                return json.loads((work/'mechanical.json').read_text(encoding='utf-8'))
        return self.once('mechanical',action)


def native_parse(rule,ctx):
    native=ctx.native()
    if native['status']=='INVALID':
        artifact=ctx.evidence.write('native/invalid.json',native)
        return dict(status='FAIL',reason=native['error'],evidence=[artifact])
    return dict(status='PASS',evidence=['native/native.json'])


def design_integrity(rule,ctx):
    issues=ctx.native()['integrity_issues']
    return dict(status='FAIL' if issues else 'PASS',measurements=dict(issues=issues),evidence=['native/native.json'])


def manufacturing_drc(rule,ctx):
    entries=ctx.native()['drc']
    violations=[v for v in entries if v['blocking'] and v['type']!='unconnected_items']
    return dict(status='FAIL' if violations else 'PASS',measurements=dict(violations=violations),evidence=['native/drc.txt','native/native.json'])


def connectivity(rule,ctx):
    violations=[v for v in ctx.native()['drc'] if v['type'] in {'unconnected_items','shorting_items'}]
    return dict(status='FAIL' if violations else 'PASS',measurements=dict(violations=violations),evidence=['native/drc.txt','native/copper.json'])


def assertions(rule,ctx):
    row=pcb_contract.netlist_assertions(ctx.native()['components'],ctx.pcb['netlist_assertions'])
    artifact=ctx.evidence.write('native/assertions.json',row)
    return dict(status=row['status'],measurements=row,evidence=[artifact])


def schematic_parity(rule,ctx):
    row=ctx.schematic()
    return dict(status=row['status'],measurements=row,evidence=['schematic/parity.json','schematic/schematic.xml'])


def legacy_layout(rule,ctx):
    data=ctx.layout(); key=rule['parameters']['criterion']
    if key not in data['criteria']: raise EvaluationError('Missing requested routing/placement result')
    row=data['criteria'][key]
    return dict(status=row['status'],measurements=row,evidence=['layout/layout.json'])


def mechanical(rule,ctx):
    data=ctx.mechanical(); selection=rule['parameters']['selection']
    if selection=='model': row=data['pcb_model']
    else:
        checks=data['mechanical_fit']['checks']
        ref=rule['objects'].get('reference')
        if selection=='containment': chosen=[c for c in checks if c['pair']==ref+':assembly_space']
        elif selection=='enclosure': chosen=[c for c in checks if c['pair']==ref+':enclosure']
        elif selection=='pcb_collision': chosen=[c for c in checks if c['pair']==ref+':pcb']
        elif selection=='terminal': chosen=[c for c in checks if c['pair'].startswith('terminal/'+rule['objects']['terminal']+':')]
        elif selection=='part_collisions':
            refs=set(ctx.pcb['mechanical']['components'])
            chosen=[c for c in checks if len(c['pair'].split(':'))==2 and set(c['pair'].split(':'))<=refs]
            # A single-component board has a predeclared empty pair set.
            if not chosen and len(refs)==1:
                return dict(status='PASS',measurements=dict(checked_pairs=[]),evidence=['mechanical/mechanical.json'])
        else: raise EvaluationError('Unknown mechanical selection')
        if not chosen: raise EvaluationError('Mechanical worker did not cover requested object')
        row=dict(status='PASS' if all(c['status']=='PASS' for c in chosen) else 'FAIL',checks=chosen)
    return dict(status=row['status'],measurements=row,evidence=['mechanical/mechanical.json','mechanical/board-envelope.step'])


HANDLERS={'native_parse':native_parse,'check_design_integrity':design_integrity,
 'check_native_manufacturing_drc':manufacturing_drc,'check_physical_connectivity':connectivity,
 'check_netlist_assertions':assertions,'check_schematic_parity':schematic_parity,
 'routing_witness':legacy_layout,'mechanical_checks':mechanical}

from engineering_rules import HANDLERS as ENGINEERING_HANDLERS
HANDLERS.update(ENGINEERING_HANDLERS)
from layout_parasitics import run_layout_spice_cases
HANDLERS['run_layout_spice_cases']=run_layout_spice_cases


def verify_board(spec_path,candidate_path,logs):
    spec_path=Path(spec_path).resolve(); evidence=RunEvidence(logs,spec_path,candidate_path)
    try:
        spec=load_spec(spec_path); pcb=validate_pcb_spec(spec,spec_path.parent)
        rules=load_rule_registry(pcb); evidence.write('resolved-rules.json',rules)
        resources={spec_path.name,pcb['template'],*pcb_contract.private_resources(pcb),
                   *(m['file'] for m in spec.get('models',{}).values()),*(c['deck'] for c in spec['cases'])}
        evidence.bind_trusted_inputs(spec_path.parent,resources,HERE)
        ctx=Context(spec,spec_path.parent,candidate_path,evidence)
        from engineering_rules import coverage
        validation=coverage({},ctx)
        if validation['status']!='PASS': raise EvaluationError('Invalid acceptance coverage')
        outcomes=execute_rules(rules,'submission',HANDLERS,ctx,evidence)
        report=aggregate_submission_rules(outcomes,rules)
        report.update(contract=pcb['engineering']['version'],rules=outcomes)
        report=evidence.finish(report)
    except (KeyboardInterrupt,SystemExit) as exc:
        report=evidence.finish(dict(status='EVALUATOR_ERROR',score=None,error='INTERRUPTED',detail=str(exc)),complete=False)
    except Exception as exc:
        evidence.write('error.json',dict(type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc()))
        report=evidence.finish(dict(status='EVALUATOR_ERROR',score=None,error=str(exc)))
    print(json.dumps(report,ensure_ascii=False,allow_nan=False))
    return 0 if report['score'] in (0,1) else 2
