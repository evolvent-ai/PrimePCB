"""Mandatory PCB acceptance rules and binary result aggregation."""
from __future__ import annotations
import math
import re
from spice import EvaluationError

VERSION = 'pcb-engineering-v3.2'
STATUSES = {'PASS', 'FAIL', 'BLOCKED', 'EVALUATOR_ERROR'}
BOUNDED_METHODS = {'pin_path', 'sensitive_exposure', 'functional_flow',
                   'local_copper_loop', 'return_reference', 'power_branch', 'board_organization'}


def load_rule_registry(pcb):
    contract = pcb.get('engineering')
    if not isinstance(contract, dict) or contract.get('version') != VERSION:
        raise EvaluationError('Missing or unsupported engineering rule contract')
    if contract.get('measurements'):
        raise EvaluationError('The acceptance registry cannot contain unscored checks')
    rules = contract.get('rules')
    if not isinstance(rules, list) or not rules:
        raise EvaluationError('The acceptance registry must contain mandatory rules')
    required = {'id', 'version', 'method', 'phase', 'severity', 'objects', 'requires',
                'basis', 'parameters', 'applicability', 'requirement_ids', 'evidence'}
    by_id = {}
    for rule in rules:
        if not isinstance(rule, dict) or set(rule) != required:
            raise EvaluationError('Incomplete or unknown acceptance rule fields')
        rid = rule['id']
        if not isinstance(rid, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', rid) or rid in by_id:
            raise EvaluationError('Acceptance rule IDs must be unique nonempty strings')
        if rule['phase'] != 'submission' or rule['severity'] != 'hard':
            raise EvaluationError(f'{rid}: acceptance rules must be mandatory submission checks')
        if not isinstance(rule['version'], str) or not rule['version'] or not rule['method']:
            raise EvaluationError(f'{rid}: missing rule or method version')
        if not isinstance(rule['requires'], list) or len(set(rule['requires'])) != len(rule['requires']):
            raise EvaluationError(f'{rid}: invalid dependencies')
        if not isinstance(rule['objects'], dict) or not isinstance(rule['parameters'], dict):
            raise EvaluationError(f'{rid}: objects and parameters must be objects')
        if not isinstance(rule['basis'], dict) or not rule['basis'].get('source'):
            raise EvaluationError(f'{rid}: missing requirement description')
        if not rule['requirement_ids'] or not isinstance(rule['evidence'], list) or not rule['evidence']:
            raise EvaluationError(f'{rid}: requirement and evidence coverage are required')
        if rule['applicability'] != {'status': 'APPLICABLE'}:
            raise EvaluationError(f'{rid}: omit inapplicable checks from the acceptance registry')
        if rule['method'] == 'validate_task_coverage':
            raise EvaluationError('Task configuration validation is not a candidate acceptance rule')
        if rule['method'] in BOUNDED_METHODS:
            limit = rule['parameters'].get('acceptance')
            if not isinstance(limit, dict) or not limit.get('source') or not limit.get('approved_by'):
                raise EvaluationError(f'{rid}: missing declared numerical acceptance')
            bounds = limit.get('bounds')
            if not isinstance(bounds, dict) or not bounds:
                raise EvaluationError(f'{rid}: numerical acceptance cannot be empty')
            for metric, interval in bounds.items():
                if not metric or not isinstance(interval, dict) or not interval or set(interval) - {'min', 'max'}:
                    raise EvaluationError(f'{rid}: invalid bounds for {metric}')
                if any(type(v) not in (int, float) or not math.isfinite(v) for v in interval.values()):
                    raise EvaluationError(f'{rid}: bounds must be finite numbers')
                if interval.get('min', -math.inf) > interval.get('max', math.inf):
                    raise EvaluationError(f'{rid}: contradictory bounds for {metric}')
        by_id[rid] = rule
    for rid, rule in by_id.items():
        if not set(rule['requires']) <= by_id.keys():
            raise EvaluationError(f'{rid}: undeclared dependencies')
    visited, active, ordered = set(), set(), []
    def visit(rid):
        if rid in active:
            raise EvaluationError('Cyclic rule dependencies')
        if rid in visited:
            return
        active.add(rid)
        for dependency in by_id[rid]['requires']:
            visit(dependency)
        active.remove(rid)
        visited.add(rid)
        ordered.append(by_id[rid])
    for rid in by_id:
        visit(rid)
    return ordered


def result(rule, status, reason=None, measurements=None, evidence=None, **detail):
    if status not in STATUSES:
        raise EvaluationError('Unknown acceptance result status')
    row = dict(rule_id=rule['id'], rule_version=rule['version'], method=rule['method'],
               phase=rule['phase'], severity=rule['severity'], objects=rule['objects'],
               status=status, measurements=measurements or {}, evidence=evidence or [], **detail)
    if reason:
        row['reason'] = reason
    return row


def execute_rules(rules, phase, handlers, context, evidence):
    outcomes = {}
    for rule in (r for r in rules if r['phase'] == phase):
        rid = rule['id']
        blocked = {d: outcomes[d]['status'] for d in rule['requires'] if outcomes[d]['status'] != 'PASS'}
        if blocked:
            if rule['method'] == 'run_layout_spice_cases':
                from layout_parasitics import record_layout_spice_dependency_block
                data = record_layout_spice_dependency_block(rule, context, blocked)
                row = result(rule, data.pop('status'), **data, dependencies=blocked)
            else:
                row = result(rule, 'BLOCKED', 'DEPENDENCY_NOT_PASSED', dependencies=blocked)
        else:
            try:
                handler = handlers.get(rule['method'])
                if handler is None:
                    raise EvaluationError(f'No implementation for {rule["method"]}')
                data = handler(rule, context)
                row = result(rule, data.pop('status'), **data)
                if row['status'] in {'PASS', 'FAIL'} and not row['evidence']:
                    raise EvaluationError(f'{rid}: missing acceptance evidence')
                for relative in row['evidence']:
                    if not evidence.path(relative).is_file():
                        raise EvaluationError(f'{rid}: evidence file does not exist: {relative}')
            except Exception as exc:
                row = result(rule, 'EVALUATOR_ERROR', str(exc), error_type=type(exc).__name__)
        row['result_artifact'] = evidence.write('rules/' + rid + '.json', row)
        outcomes[rid] = row
        evidence.event('rule/' + rid, row['status'])
    return outcomes


def aggregate_submission_rules(results, expected_rules=None):
    rows = list(results.values())
    invalid = [r.get('rule_id', '<unknown>') for r in rows
               if r.get('severity') != 'hard' or r.get('status') not in STATUSES]
    missing = []
    unexpected = []
    if expected_rules is not None:
        expected = {r['id'] for r in expected_rules if r['phase'] == 'submission'}
        missing = sorted(expected - results.keys())
        unexpected = sorted(results.keys() - expected)
    invalid.extend(key for key,row in results.items() if row.get('rule_id') != key)
    if expected_rules is not None:
        declared={r['id']:r for r in expected_rules if r['phase']=='submission'}
        invalid.extend(key for key,row in results.items() if key in declared and any(
            row.get(field)!=declared[key][field] for field in ('method','phase','severity')))
    if expected_rules is not None:
        invalid.extend(key for key,row in results.items() if key in declared and
                       row.get('rule_version') != declared[key]['version'])
    failures = [r['rule_id'] for r in rows if r.get('status') == 'FAIL']
    errors = [r['rule_id'] for r in rows if r.get('status') == 'EVALUATOR_ERROR']
    blocked = [r['rule_id'] for r in rows if r.get('status') == 'BLOCKED']
    independent_blocks = [r['rule_id'] for r in rows if r.get('status') == 'BLOCKED'
                          and not r.get('reason', '').startswith('DEPENDENCY_NOT_PASSED')]
    if not rows or invalid or missing or unexpected or errors:
        status, score = 'EVALUATOR_ERROR', None
    elif independent_blocks:
        status, score = 'BLOCKED', None
    elif failures:
        status, score = 'FAIL', 0
    elif blocked:
        status, score = 'BLOCKED', None
    else:
        status, score = 'PASS', 1
    return dict(status=status, score=score, failed_rules=failures, evaluator_errors=errors,
                blocked_rules=blocked, invalid_rules=invalid, missing_rules=missing,
                unexpected_rules=unexpected)
