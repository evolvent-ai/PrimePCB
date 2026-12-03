"""Run fixed source ERC and ideal SPICE as publication baseline, never layout score."""
import argparse
import json
import copy
from pathlib import Path
import re
import shutil
import traceback
from evidence import RunEvidence
from ideal_circuit import circuit_from_board
from pcb_sexpr import sexpr
import pcb_contract
from spice import evaluate,load_spec,trusted_path


def components(path):
    result={}
    for fp in sexpr(Path(path).read_text(encoding='utf-8-sig')):
        if not isinstance(fp,list) or not fp or fp[0]!='footprint': continue
        properties={x[1]:x[2] for x in fp if isinstance(x,list) and x and x[0]=='property'}
        for x in fp:
            if isinstance(x,list) and x and x[0]=='fp_text' and x[1] in ('reference','value'):
                properties.setdefault(x[1].title(),x[2])
        pads={}
        for pad in (x for x in fp if isinstance(x,list) and x and x[0]=='pad'):
            net=next((x[-1] for x in pad if isinstance(x,list) and x and x[0]=='net'),'')
            pads.setdefault(pad[1],[]).append(net)
        ref=properties['Reference']
        if ref in result: raise ValueError('Duplicate template reference')
        result[ref]=dict(value=properties.get('Value',''),footprint=fp[1],pads=pads)
    return result


def run(spec_path,logs):
    spec_path=Path(spec_path).resolve(); spec=load_spec(spec_path); root=spec_path.parent
    template=trusted_path(root,spec['pcb']['template'])
    evidence=RunEvidence(logs,spec_path,template,run_kind='source-baseline')
    report=dict(status='EVALUATOR_ERROR',score=None)
    try:
        trusted={spec_path.name,spec['pcb']['template'],*pcb_contract.private_resources(spec['pcb']),
                 *(m['file'] for m in spec.get('models',{}).values()),*(c['deck'] for c in spec['cases'])}
        evidence.bind_trusted_inputs(root,trusted,Path(__file__).parent)
        inventory=components(template)
        with evidence.stage('source-circuit') as work:
            erc,parity=pcb_contract.check_schematic(spec['pcb'],root,work,inventory,run_erc=True)
            evidence.write('source-circuit/parity.json',parity)
        with evidence.stage('ideal-spice') as work:
            source=circuit_from_board(inventory,spec)
            # The ideal source merges an external port's entire named net to
            # its DUT port. A physical probe alias on that net (e.g. C1.2)
            # must therefore resolve to COM in this source-only evaluation.
            # Layout evaluation retains its separate physical terminal nodes.
            aliases={}
            for port,(ref,pin) in spec['pcb']['ports'].items():
                names=set(inventory[ref]['pads'][pin])
                if len(names)!=1: raise ValueError('Ambiguous ideal source port net')
                alias=spec['pcb']['probe_aliases'].get(next(iter(names)))
                if alias: aliases[alias]=port
            expanded=copy.deepcopy(spec)
            inputs=work/'trusted-inputs'
            inputs.mkdir()
            for meta in expanded.get('models',{}).values():
                destination=inputs/meta['file']
                destination.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(trusted_path(root,meta['file']),destination)
            for case in expanded['cases']:
                deck=trusted_path(root,case['deck']).read_text(encoding='utf-8')
                for alias,port in aliases.items():
                    deck=re.sub(r'(?<=\.)'+re.escape(alias)+r'(?![A-Za-z0-9_])',
                                lambda match:port,deck,flags=re.I)
                destination=inputs/case['deck']
                destination.parent.mkdir(parents=True,exist_ok=True)
                destination.write_text(deck,encoding='utf-8')
            evidence.write('ideal-spice/external-probe-expansion.json',aliases)
            checks,measurements,failures=evaluate(source,expanded,inputs,work)
            evidence.write('ideal-spice/results.json',dict(checks=checks,measurements=measurements,failures=failures))
        passed=erc['status']=='PASS' and parity['status']=='PASS' and all(checks.values())
        report=dict(status='PASS' if passed else 'FAIL',score=None,source_erc=erc,schematic_parity=parity,
                    ideal_checks=checks,failures=failures,scope='Source baseline only; no candidate layout acceptance')
    except Exception as exc:
        evidence.write('error.json',dict(error=str(exc),traceback=traceback.format_exc()))
        report.update(error=str(exc))
    evidence.finish(report)
    return 0 if report['status']=='PASS' else 2


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spec',required=True,type=Path); parser.add_argument('--logs',required=True,type=Path)
    args=parser.parse_args(); raise SystemExit(run(args.spec,args.logs))
