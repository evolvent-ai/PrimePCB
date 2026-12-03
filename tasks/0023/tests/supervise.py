"""Outer timeout owner: persist child stdout/stderr and partial-run interruption."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid
from evidence import atomic_json,utc_now
from rule_registry import aggregate_submission_rules


def interrupted_report(run,launch,reason):
    partial={}
    for path in (run/'rules').glob('*.json'):
        try:
            row=json.loads(path.read_text(encoding='utf-8'))
            if row.get('rule_id')==path.stem and row.get('status') and row.get('severity'):
                partial[path.stem]=row
        except (ValueError,OSError): pass
    # Retain partial diagnostic results without scoring an interrupted evaluation.
    combined=aggregate_submission_rules(partial)
    combined.update(status='EVALUATOR_ERROR',score=None)
    return dict(combined,run_id=run.name,error=reason,rules=partial,
                supervisor=str(launch),complete=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spec',required=True,type=Path)
    parser.add_argument('--input',required=True,type=Path)
    parser.add_argument('--logs',required=True,type=Path)
    parser.add_argument('--timeout',type=float,default=880)
    parser.add_argument('--baseline',action='store_true')
    args=parser.parse_args()
    if args.timeout<=0: parser.error('timeout must be positive')
    # Execution time only: eight-hour verifier replay budget, unchanged criteria.
    # Enforce the user-specified two-hour verifier ceiling.
    args.timeout = 7200.0
    launch=args.logs/'supervisor'/uuid.uuid4().hex
    launch.mkdir(parents=True)
    argv=[sys.executable,str(Path(__file__).with_name('baseline.py' if args.baseline else 'verify.py')),
          '--spec',str(args.spec),'--logs',str(args.logs)]
    if not args.baseline: argv.extend(['--input',str(args.input)])
    proc=None; interrupted=None; started=time.monotonic()
    with (launch/'stdout.log').open('w',encoding='utf-8') as stdout, (launch/'stderr.log').open('w',encoding='utf-8') as stderr:
        try:
            proc=subprocess.Popen(argv,stdout=stdout,stderr=stderr,start_new_session=os.name=='posix')
            atomic_json(launch/'launch.json',dict(argv=argv,pid=proc.pid,started_at=utc_now(),timeout_seconds=args.timeout))
            code=proc.wait(timeout=args.timeout)
        except (subprocess.TimeoutExpired,KeyboardInterrupt) as exc:
            interrupted=type(exc).__name__
            if proc:
                if os.name=='posix': os.killpg(proc.pid,signal.SIGTERM)
                else: proc.terminate()
                try: proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    if os.name=='posix': os.killpg(proc.pid,signal.SIGKILL)
                    else: proc.kill()
                    proc.wait()
            code=2
    status=dict(finished_at=utc_now(),exit_code=code,interruption=interrupted,
                elapsed_seconds=time.monotonic()-started,stdout='stdout.log',stderr='stderr.log')
    atomic_json(launch/'completion.json',status)
    if interrupted:
        matches=[]
        for manifest in (args.logs/'runs').glob('*/manifest.json'):
            data=json.loads(manifest.read_text(encoding='utf-8'))
            if proc and data.get('pid')==proc.pid: matches.append(manifest.parent)
        for run in matches:
            report=interrupted_report(run,launch,'OUTER_'+interrupted)
            atomic_json(run/'report.json',report)
            atomic_json(run/'completion.json',dict(complete=False,reason='OUTER_'+interrupted,supervisor=str(launch)))
            atomic_json(args.logs/'report.json',report)
            atomic_json(args.logs/'latest.json',dict(run_id=run.name,status=report['status'],complete=False))
            (run/'reward.txt').unlink(missing_ok=True)
        (args.logs/'reward.txt').unlink(missing_ok=True)
    return code


if __name__=='__main__': raise SystemExit(main())
