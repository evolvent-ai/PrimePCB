"""Internal ngspice measurements for circuits extracted from PCB submissions.

The task owns spec.json, benches and model files. Candidates supply devices and
connections only. No reference netlist is loaded by this evaluator.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import subprocess
import time


class InvalidSubmission(ValueError):
    pass


class EvaluationError(RuntimeError):
    pass


class EvaluationTimeout(EvaluationError):
    pass


IDENT = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")
NODE = re.compile(r"[A-Za-z0-9_+.-]+\Z")
NUMBER = re.compile(r"([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)(meg|[tgkmunpf])?\Z", re.I)
SCALES = {"": 1, "t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3,
          "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15}
MEASURE = re.compile(r"^\s*([a-z][a-z0-9_]*)\s*=\s*(\S+)", re.I)
NUMERIC_DIRECTIVE = re.compile(r"^\.(options|tran|ac|dc|op)\b(.*)$", re.I)


def validate_simulation_numerics(deck):
    """Return an auditable numerical-control record for a trusted SPICE deck.

    The record distinguishes declared controls from missing qualification.  It
    never treats a simulator exit code or a nominal deck as proof that a
    parasitic model is numerically qualified; sensitivity runs remain an
    explicit requirement for that claim.
    """
    controls = []
    issues = []
    for raw in deck.splitlines():
        line = raw.split('$', 1)[0].strip()
        if not line or line.startswith('*'):
            continue
        match = NUMERIC_DIRECTIVE.match(line)
        if match:
            controls.append({'directive': match[1].lower(), 'text': line})
    options = [row['text'] for row in controls if row['directive'] == 'options']
    analyses = [row['directive'] for row in controls if row['directive'] in {'tran', 'ac', 'dc', 'op'}]
    if not analyses:
        issues.append('missing_analysis_directive')
    if not options or any('reltol' not in row.lower() for row in options):
        issues.append('explicit_reltol_not_declared')
    if any(row['directive'] == 'tran' and len(row['text'].split()) < 3 for row in controls):
        issues.append('incomplete_transient_controls')
    issues.append('sensitivity_sweep_not_run')
    return {
        'schema': 'pcb-simulation-numerical-validity-v1',
        'controls': controls,
        'analyses': analyses,
        'sensitivity': {'required': True, 'status': 'NOT_RUN',
                        'reason': 'No tolerance/time-step/auxiliary-conductance sensitivity sweep is run by this evaluator'},
        'status': 'PASS' if not issues else 'PARTIAL',
        'issues': issues,
        'qualification_scope': 'deck-control-audit-only; not solver or parasitic-model qualification',
    }


def numeric(text):
    match = NUMBER.fullmatch(text)
    if not match:
        raise InvalidSubmission(f"Unsupported numeric value {text!r}; use SPICE units (meg for mega)")
    value = float(match[1]) * SCALES[(match[2] or "").lower()]
    if not math.isfinite(value):
        raise InvalidSubmission("Non-finite component value")
    return value


def trusted_path(root, relative):
    root = Path(root).resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise EvaluationError(f"Missing or unsafe trusted resource: {relative}")
    return path


def load_spec(path):
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    if spec.get("version") != 1:
        raise EvaluationError("Expected spec version 1")
    dut = spec["dut"]
    if not IDENT.fullmatch(dut["name"]) or not dut["pins"] or len(set(dut["pins"])) != len(dut["pins"]):
        raise EvaluationError("Invalid DUT name or port list")
    if any(not IDENT.fullmatch(p) for p in dut["pins"]):
        raise EvaluationError("DUT ports must be simple named labels")
    if not dut["allowed_elements"] or not set(dut["allowed_elements"]) <= set("RCLDXQM"):
        raise EvaluationError("Supported devices: R C L D X Q M")
    cases = spec["cases"]
    if not cases or len({c["id"] for c in cases}) != len(cases):
        raise EvaluationError("Declare unique nonempty operating cases")
    for case in cases:
        if not IDENT.fullmatch(case["id"]) or not case["measures"]:
            raise EvaluationError("Invalid case ID or empty measurements")
        for name, bounds in case["measures"].items():
            if not IDENT.fullmatch(name) or not bounds or not set(bounds) <= {"min", "max"}:
                raise EvaluationError("Measurements require named min/max bounds")
            if any(type(v) not in (float, int) or not math.isfinite(v) for v in bounds.values()):
                raise EvaluationError("Measurement bounds must be finite")
            if bounds.get("min", -math.inf) > bounds.get("max", math.inf):
                raise EvaluationError("Contradictory measurement bounds")
    return spec


def clean_lines(source):
    if len(source) > 200_000:
        raise InvalidSubmission("Netlist exceeds 200 KB")
    lines = []
    for raw in source.splitlines():
        line = raw.split("$", 1)[0].strip()
        if not line or line.startswith("*"):
            continue
        if line.startswith("+"):
            if not lines:
                raise InvalidSubmission("Orphan continuation line")
            lines[-1] += " " + line[1:].strip()
        else:
            lines.append(line)
    return lines


def validate_netlist(source, spec):
    lines = clean_lines(source)
    dut = spec["dut"]
    expected = [".subckt", dut["name"], *dut["pins"]]
    if len(lines) < 3 or [p.lower() for p in lines[0].split()] != [p.lower() for p in expected]:
        raise InvalidSubmission("Required interface: " + " ".join(expected))
    ending = lines[-1].lower().split()
    if ending not in ([".ends"], [".ends", dut["name"].lower()]):
        raise InvalidSubmission("Missing matching .ends")
    models = {k.lower(): v for k, v in spec.get("models", {}).items()}
    seen = set()
    if len(lines) - 2 > dut.get("max_devices", 200):
        raise InvalidSubmission("Device budget exceeded")
    for line in lines[1:-1]:
        fields = line.split()
        name = fields[0]
        if not IDENT.fullmatch(name) or name.lower() in seen:
            raise InvalidSubmission(f"Unsupported directive or duplicate device: {name}")
        seen.add(name.lower())
        kind = name[0].upper()
        if kind not in dut["allowed_elements"]:
            raise InvalidSubmission(f"Device type {kind} is not permitted")
        if kind in "RCL":
            if len(fields) != 4 or numeric(fields[3]) <= 0:
                raise InvalidSubmission(f"{name}: require two pins and a positive finite value")
            nodes = fields[1:3]
        elif kind == "X":
            model = models.get(fields[-1].lower())
            if not model or model["kind"] != "subckt" or len(fields) != model["pins"] + 2:
                raise InvalidSubmission(f"{name}: unknown subcircuit or incorrect pin count")
            nodes = fields[1:-1]
        else:
            count = {"D": 2, "Q": 3, "M": 4}[kind]
            if len(fields) < count + 2:
                raise InvalidSubmission(f"{name}: missing pins/model")
            model = models.get(fields[count + 1].lower())
            if not model or model["kind"] != kind:
                raise InvalidSubmission(f"{name}: undeclared model")
            nodes = fields[1:count + 1]
            parameters = fields[count + 2:]
            for param in parameters:
                key, separator, value = param.partition("=")
                if not separator or key.lower() not in model.get("parameters", []) or numeric(value) <= 0:
                    raise InvalidSubmission(f"{name}: unsupported model parameter {param}")
        if any(not NODE.fullmatch(n) for n in nodes):
            raise InvalidSubmission(f"{name}: invalid node name")
    return "\n".join(lines) + "\n"


def command(argv, work, timeout, env_overrides=None):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    record = dict(command=list(map(str, argv)), timeout_seconds=timeout, exit_code=None,
                  stdout='', stderr='', status='STARTED')
    try:
        result = subprocess.run(argv, cwd=work, capture_output=True, text=True,
                                timeout=timeout, env=dict(os.environ, LC_ALL="C.UTF-8", **(env_overrides or {})))
        record.update(exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr, status='FINISHED')
    except FileNotFoundError as exc:
        record.update(status='TOOL_UNAVAILABLE', error=str(exc))
        raise EvaluationError(f"Required tool unavailable: {argv[0]}") from exc
    except subprocess.TimeoutExpired as exc:
        def decoded(value):
            return value.decode('utf-8', errors='replace') if isinstance(value,bytes) else value or ''
        record.update(status='TIMEOUT', stdout=decoded(exc.stdout), stderr=decoded(exc.stderr))
        raise EvaluationTimeout(f"Tool exceeded {timeout}s: {argv[0]}") from exc
    finally:
        record['elapsed_seconds']=time.monotonic()-started
        with (work / "commands.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record,ensure_ascii=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
    return result


def solver_outcome(result):
    """Require a usable solution, not merely a successful process exit."""
    text=result.stdout+'\n'+result.stderr
    warnings=[s.strip() for s in text.splitlines()
              if re.search(r'^(?:Warning|Error|Fatal|Note:.*stepping)',s.strip(),re.I)]
    failures=[]
    transient_recovery=bool(re.search(r'Transient op finished successfully',text,re.I))
    for label,pattern in [
        ('analysis_aborted',r'timestep too small|simulation[^\n]*aborted|run simulation\(s\) aborted'),
        ('operating_point_failed',r'operating point[^\n]*failed|no convergence'),
        ('fatal_solver_error',r'(?mi)^\s*(?:fatal(?: error)?|error):')]:
        if re.search(pattern,text,re.I):failures.append(label)
    if re.search(r'source stepping failed',text,re.I) and not transient_recovery:
        failures.append('source_stepping_failed_without_recovery')
    if re.search(r'singular matrix',text,re.I) and not re.search(r'(?:gmin|source) stepping completed',text,re.I):
        failures.append('unresolved_singular_matrix')
    return dict(status='PASS' if not failures and result.returncode==0 else 'FAIL',
                exit_code=result.returncode,failures=failures,warnings=warnings,
                recovery_method='TRANSIENT_OPERATING_POINT' if transient_recovery else None,
                recovered_stepping=bool(re.search(r'(?:gmin|source) stepping completed',text,re.I)))


def simulate_with_recovery(path,work,timeout):
    """Retry numerical integration, without changing the circuit or limits."""
    original=path.read_text(encoding='utf-8');attempts=[]
    for number,method in enumerate((None,'gear','trap')):
        deck=original
        if method is not None:
            # Integration and iteration controls only: same circuit, stimulus,
            # measurement windows, timestep ceiling and acceptance tolerances.
            deck=re.sub(r'(?im)^(\s*\.options\b[^\n]*)',
                lambda m:re.sub(r'(?i)\bmethod=\S+|\bmaxord=\S+', '',m[1]),deck)
            deck,count=re.subn(r'(?im)^\s*\.end[ \t]*(?:\r?\n|$)',f'.options method={method} maxord=2 itl4=1000\n.end\n',deck)
            if count!=1:raise EvaluationError('Trusted SPICE deck has no unique terminal .end directive')
        trial=path if number==0 else path.with_name('bench-numerical-retry-%d.cir'%number)
        trial.write_text(deck,encoding='utf-8')
        try:
            result=command(['ngspice','-b',str(trial)],work,timeout)
            outcome=solver_outcome(result)
            attempts.append(dict(attempt=number,method=method or 'authored',outcome=outcome))
            if outcome['status']=='PASS':
                (work/'numerical-recovery.json').write_text(json.dumps(attempts,indent=2))
                return result
        except EvaluationTimeout as exc:
            attempts.append(dict(attempt=number,method=method or 'authored',error=str(exc)))
        (work/'numerical-recovery.json').write_text(json.dumps(attempts,indent=2))
    raise EvaluationError('SPICE numerical integration remained unavailable after recorded retries')


def evaluate(source, spec, spec_root, work, netlist_validator=None):
    """Run trusted benches against the submitted circuit, never against the oracle."""
    source = (netlist_validator or validate_netlist)(source, spec)
    work = Path(work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    candidate = work / "candidate.spi"
    candidate.write_text(source, encoding="utf-8")
    model_paths = sorted({str(trusted_path(spec_root, m["file"])) for m in spec.get("models", {}).values()})
    model_lines = "\n".join(f'.include "{p}"' for p in model_paths)
    checks, measurements, failures = {}, {}, {}
    numeric_records = {}
    for case in spec["cases"]:
        case_dir = work / case["id"]
        case_dir.mkdir(exist_ok=True)
        deck = trusted_path(spec_root, case["deck"]).read_text(encoding="utf-8")
        if "{{DUT}}" not in deck or (model_paths and "{{MODELS}}" not in deck):
            raise EvaluationError("Bench must include {{DUT}} and declared {{MODELS}}")
        deck = deck.replace("{{DUT}}", str(candidate)).replace("{{MODELS}}", model_lines)
        numeric_records[case['id']] = validate_simulation_numerics(deck)
        (work / 'numerical-validity.json').write_text(
            json.dumps({'schema': 'pcb-simulation-numerical-audit-v1', 'cases': numeric_records},
                       ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        path = case_dir / "bench.cir"
        path.write_text(deck, encoding="utf-8")
        result = simulate_with_recovery(path, case_dir, spec.get("timeout_seconds", 45))
        outcome = solver_outcome(result)
        numeric_records[case['id']]['solver'] = outcome
        (work / 'numerical-validity.json').write_text(json.dumps(
            {'schema':'pcb-simulation-numerical-audit-v1','cases':numeric_records},indent=2)+'\n',encoding='utf-8')
        if outcome['status'] != 'PASS':
            raise EvaluationError(f"Unreliable simulation {case['id']}: {outcome['failures']}")
        values = {}
        for line in result.stdout.splitlines():
            match = MEASURE.match(line)
            if match and match[1].lower() in {n.lower() for n in case["measures"]}:
                try:
                    value = float(match[2])
                    if math.isfinite(value):
                        values[match[1].lower()] = value
                except ValueError:
                    pass
        if case.get('paired_transition_measurements'):
            from transition_measurements import printed_trace, paired_transition
            try:
                points = printed_trace(result.stdout)
                witnesses = {}
                for name, rule in case['paired_transition_measurements'].items():
                    if name not in case['measures']:
                        raise ValueError('Unknown paired transition measurement')
                    witness = paired_transition(points, rule)
                    witness['raw_ngspice_measurement_s'] = values.get(name)
                    values[name] = witness['duration_s']
                    witnesses[name] = witness
                (case_dir/'transition-witnesses.json').write_text(
                    json.dumps(witnesses,indent=2),encoding='utf8')
            except ValueError as exc:
                raise EvaluationError('Invalid paired transient measurement: '+str(exc)) from exc
        measurements[case["id"]] = values
        # Missing/non-finite measurements and simulator failures are not evidence
        # of a layout defect. Preserve the raw command log before raising.
        missing=[n for n in case['measures'] if n.lower() not in values]
        if result.returncode or missing:
            raise EvaluationError(f"Invalid simulation {case['id']}: exit={result.returncode}, missing={missing}")
        for name, bounds in case["measures"].items():
            check_id = case["id"] + "." + name
            value = values.get(name.lower())
            checks[check_id] = (result.returncode == 0 and value is not None
                                and bounds.get("min", -math.inf) <= value <= bounds.get("max", math.inf))
            if not checks[check_id]:
                failures[check_id] = {"measured": value, "required": bounds,
                    "reason": "simulation failed" if result.returncode else "missing/non-finite/out-of-range measurement"}
    return checks, measurements, failures


def passive_value(value, kind):
    """Normalize common schematic units without treating uppercase M as milli."""
    value = re.sub(r"\s+", "", value).replace("\u00b5", "u").replace("\u03bc", "u")
    if kind == "R":
        value = re.sub(r"(?:\u03a9|ohms?)$", "", value, flags=re.I)
    elif kind == "C" and value.endswith("F"):
        value = value[:-1]
    elif kind == "L" and value.endswith(("H", "h")):
        value = value[:-1]
    shorthand = re.fullmatch(r"(\d*)([RrKkM])(\d+)", value) if kind == "R" else None
    if shorthand:
        scale = {"R": "", "r": "", "K": "k", "k": "k", "M": "meg"}[shorthand[2]]
        value = (shorthand[1] or "0") + "." + shorthand[3] + scale
    elif value.endswith("M"):
        value = value[:-1] + "meg"
    elif kind == "R" and value.endswith(("R", "r")):
        value = value[:-1]
    numeric(value)
    return value

