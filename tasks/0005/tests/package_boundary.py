"""Versioned solver/public-input and separate-grader boundary for engineering v3."""
import hashlib
import json
from pathlib import Path
import tomllib
import math

VERSION='pcb-engineering-v3.2'
RUNTIME_PREFIX_SHA256='044c8e1b73b4feda2ab5b502c062419b854a918f7a2eca16c9d551a875c35e53'
ARTIFACTS=[dict(source='/app/design.kicad_pcb',destination='app/design.kicad_pcb')]
SOLVER_IGNORE='*\n!Dockerfile\n!.dockerignore\n!app/\n!app/design.kicad_pcb\n!app/inputs/\n!app/inputs/**\n'
GRADER_IGNORE='__pycache__\n**/__pycache__\n*.pyc\n**/*.pyc\n'
SOLVER_SUFFIX='COPY app/design.kicad_pcb /app/design.kicad_pcb\nCOPY app/inputs/ /app/inputs/\nWORKDIR /app\nCMD ["bash"]\n'
GRADER_SUFFIX='RUN mkdir -p /app\nCOPY . /tests\nWORKDIR /app\nCMD ["bash"]\n'


def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def config(task):
    value=tomllib.loads((Path(task)/'task.toml').read_text(encoding='utf-8-sig'))
    if value.get('metadata',{}).get('verifier_contract')!=VERSION:
        raise ValueError('Unsupported verifier contract version')
    if value.get('verifier',{}).get('environment_mode')!='separate' or value.get('artifacts')!=ARTIFACTS:
        raise ValueError('Expected explicit PCB artifact and separate verifier')
    if value.get('steps') or any(k in value.get('verifier',{}) for k in ['environment','collect','env']):
        raise ValueError('Unexpected artifact/verifier environment override')
    if 'verification_criteria' in value['metadata']: raise ValueError('Rule counts are not an acceptance contract')
    for group in ['agent','verifier']:
        timeout=value.get(group,{}).get('timeout_sec')
        if type(timeout) not in (int,float) or not math.isfinite(timeout) or timeout<=0: raise ValueError('Invalid '+group+' timeout')
    return value


def runtime_prefix(task):
    source=(Path(task)/'environment/Dockerfile').read_text(encoding='utf-8')
    if not source.endswith(SOLVER_SUFFIX): raise ValueError('Unexpected solver runtime instructions')
    prefix=source[:-len(SOLVER_SUFFIX)]
    if hashlib.sha256(prefix.encode()).hexdigest()!=RUNTIME_PREFIX_SHA256:
        raise ValueError('Unapproved public CAD runtime prefix')
    return prefix


def validate_task(task):
    task=Path(task); cfg=config(task); prefix=runtime_prefix(task)
    if cfg.get('environment',{}).get('workdir')!='/app': raise ValueError('Expected solver workdir /app')
    allowed_env={'build_timeout_sec','cpus','memory_mb','storage_mb','gpus','workdir','network_mode','allowed_hosts','os'}
    if cfg.get('environment',{}).keys()-allowed_env: raise ValueError('Unexpected solver environment overrides')
    public=task/'environment/app/inputs'
    manifest=json.loads((public/'manifest.json').read_text(encoding='utf-8'))['files']
    allowed={'Dockerfile','.dockerignore','app/design.kicad_pcb','app/inputs/manifest.json'}|{'app/inputs/'+p for p in manifest}
    actual=set()
    for path in (task/'environment').rglob('*'):
        if path.is_symlink(): raise ValueError('Symlink in public task input')
        if path.is_file(): actual.add(path.relative_to(task/'environment').as_posix())
    if actual!=allowed: raise ValueError('Public task file allowlist mismatch')
    for relative,expected in manifest.items():
        path=(public/relative).resolve()
        if not path.is_relative_to(public.resolve()) or digest(path)!=expected: raise ValueError('Public manifest hash mismatch')
    if (task/'environment/.dockerignore').read_text()!=SOLVER_IGNORE: raise ValueError('Solver build-context allowlist mismatch')
    spec=json.loads((task/'tests/spec.json').read_text(encoding='utf-8'))
    pcb=spec['pcb']; mech=pcb['mechanical']; sch=pcb['schematic']
    declared={*sch['files'],mech['enclosure'],mech['assembly_space'],*(m['file'] for m in mech['components'].values()),
              'engineering-requirements.json','physical-contract.json'}
    source=pcb.get('physical_contract',{}).get('parameter_sources',{}).get('file')
    if source: declared.add(source)
    declared.update(row['file'] for row in pcb.get('public_supporting_files', []))
    revision=pcb.get('physical_contract',{}).get('benchmark_measurement_contract',{}).get('timer_model_parameters')
    if revision:
        if not isinstance(revision,str) or Path(revision).suffix!='.json':
            raise ValueError('Invalid declared timer model parameters')
        declared.add(revision)
    if set(manifest)!=declared: raise ValueError('Undeclared solver-visible input')
    published=json.loads((public/'engineering-requirements.json').read_text(encoding='utf-8'))
    if any(published.get(k)!=pcb['engineering'].get(k) for k in ['version','rules','coverage','measurements']):
        raise ValueError('Public rules differ from actual loaded rules')
    if json.loads((public/'physical-contract.json').read_text(encoding='utf-8'))!=pcb['physical_contract']:
        raise ValueError('Public physical conditions differ from loaded model contract')
    if published.get('layout_conditions')!=pcb['layout_quality'] or published.get('placement_conditions')!=pcb.get('placement_constraints'):
        raise ValueError('Public layout conditions differ from actual conditions')
    private=(task/'tests').resolve(); template=(private/spec['pcb']['template']).resolve()
    if revision:
        trusted=(private/revision).resolve()
        if not trusted.is_relative_to(private) or not trusted.is_file() or digest(trusted)!=digest(public/revision):
            raise ValueError('Public timer model parameters differ from the supplied model record')
    if not template.is_relative_to(private) or digest(template)!=digest(task/'environment/app/design.kicad_pcb'):
        raise ValueError('Starter board differs from frozen template')
    for name in spec['pcb']['schematic']['files']:
        if digest(private/name)!=digest(public/name): raise ValueError('Public schematic mismatch')
    if any('reference.kicad_pcb' in name or name.startswith(('tests/','solution/')) for name in manifest):
        raise ValueError('Private reference/evaluator material in public inputs')
    return dict(status='PASS',public_files=len(manifest),runtime_prefix_sha256=RUNTIME_PREFIX_SHA256)


def private_files(context):
    context=Path(context); files={}
    for path in context.rglob('*'):
        relative=path.relative_to(context)
        if path.is_symlink(): raise ValueError('Symlink in grader context')
        if '__pycache__' in relative.parts or path.suffix=='.pyc' or not path.is_file(): continue
        if any(x in {'.env','solution','reference.kicad_pcb'} for x in relative.parts): raise ValueError('Unexpected private context file')
        files[relative.as_posix()]=digest(path)
    if not {'test.sh','verify.py','supervise.py','spec.json'}<=files.keys(): raise ValueError('Incomplete grader context')
    return files


def validate_verifier(task):
    task=Path(task); config(task); private_files(task/'tests')
    expected=runtime_prefix(task)+GRADER_SUFFIX
    if (task/'tests/Dockerfile').read_text(encoding='utf-8')!=expected: raise ValueError('Grader may not install solver inputs or a fallback PCB')
    if (task/'tests/.dockerignore').read_text()!=GRADER_IGNORE: raise ValueError('Unexpected grader context exclusions')
    return dict(status='PASS')


IMAGE_PROBE='''import hashlib,json
from pathlib import Path
app=Path('/app')
assert sorted(p.name for p in app.iterdir())==['design.kicad_pcb','inputs']
root=app/'inputs'
expected=json.loads((root/'manifest.json').read_text())['files']
for name,want in expected.items():
 p=(root/name).resolve(); assert p.is_relative_to(root.resolve()) and p.is_file() and not p.is_symlink()
 assert hashlib.sha256(p.read_bytes()).hexdigest()==want
for name in ('/tests','/solution','/opt/pcb','/workspace/task'): assert not Path(name).exists(),name
print('engineering-v3 solver public-input boundary: PASS')
'''


def verifier_probe(context):
    expected={k:v for k,v in private_files(context).items() if k not in {'Dockerfile','.dockerignore'}}
    return '''import hashlib,json
from pathlib import Path
assert not Path('/app/design.kicad_pcb').exists()
assert not Path('/app/inputs').exists()
assert not Path('/solution').exists()
root=Path('/tests')
expected=json.loads(%r)
for name,want in expected.items():
 p=root/name; assert p.is_file() and not p.is_symlink()
 assert hashlib.sha256(p.read_bytes()).hexdigest()==want,name
print('engineering-v3 clean grader boundary: PASS')
'''%json.dumps(expected)
