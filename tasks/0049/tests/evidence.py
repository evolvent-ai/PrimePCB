"""Append-only run directories with durable stage and artifact provenance."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import time
import uuid


def sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp-' + uuid.uuid4().hex)
    with temporary.open('w', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def pack_probe_evidence(root):
    """Lossless archive of generated probe logs, not inputs or score evidence.

    All original file names, SHA256s and byte counts remain in the index. A
    complete reread verifies every archive member before raw files are removed.
    Reported witnesses live outside layout-probes and remain directly readable.
    """
    import shutil
    import tarfile
    directory=Path(root)/'layout'/'layout-probes'
    if not directory.is_dir():return
    files=sorted(p for p in directory.rglob('*') if p.is_file())
    if len(files)<64:return
    if any(p.is_symlink() for p in directory.rglob('*')):
        raise ValueError('Unexpected symbolic link in generated probe evidence')
    index={str(p.relative_to(directory)):dict(sha256=sha256(p),bytes=p.stat().st_size) for p in files}
    archive=directory.with_name('layout-probes.tar.gz')
    temporary=archive.with_name(archive.name+'.tmp')
    with tarfile.open(temporary,'w:gz',compresslevel=1) as tar:
        tar.add(directory,arcname='layout-probes')
    checked={}
    with tarfile.open(temporary,'r:gz') as tar:
        for entry in tar:
            if entry.isdir():continue
            if not entry.isfile():raise ValueError('Unexpected probe archive member')
            name=Path(entry.name).relative_to('layout-probes').as_posix()
            with tar.extractfile(entry) as stream:
                digest=hashlib.file_digest(stream,'sha256').hexdigest()
            checked[name]=dict(sha256=digest,bytes=entry.size)
    if checked!=index:raise ValueError('Probe archive roundtrip changed bytes')
    # Recheck source bytes before removing only these generated diagnostics.
    if any(dict(sha256=sha256(p),bytes=p.stat().st_size)!=index[str(p.relative_to(directory))] for p in files):
        raise ValueError('Probe diagnostics changed while archiving')
    os.replace(temporary,archive)
    archive_sha=sha256(archive)
    # Bound each generated download object, preserving the exact gzip bytes.
    # Slow file transport must not discard an otherwise finished evaluation.
    parts=[]
    if archive.stat().st_size>32*1024*1024:
        with archive.open('rb') as source:
            while True:
                data=source.read(32*1024*1024)
                if not data:break
                part=archive.with_name(archive.name+'.part-%04d'%len(parts))
                temporary_part=part.with_name(part.name+'.tmp')
                with temporary_part.open('wb') as stream:
                    stream.write(data);stream.flush();os.fsync(stream.fileno())
                os.replace(temporary_part,part)
                parts.append(dict(name=part.name,sha256=sha256(part),bytes=part.stat().st_size))
        digest=hashlib.sha256()
        for part in parts:
            with archive.with_name(part['name']).open('rb') as stream:
                while chunk:=stream.read(1024*1024):digest.update(chunk)
        if digest.hexdigest()!=archive_sha:raise ValueError('Split probe archive changed bytes')
    payload=dict(schema='lossless-layout-probes-v2' if parts else 'lossless-layout-probes-v1',
                 archive=archive.name,sha256=archive_sha,files=index)
    if parts:payload.update(archive_parts=parts,archive_bytes=archive.stat().st_size)
    atomic_json(directory.with_name('layout-probes-index.json'),payload)
    if parts:archive.unlink()
    shutil.rmtree(directory)


class RunEvidence:
    def __init__(self, logs, spec_path, candidate, run_kind='submission'):
        self.logs = Path(logs).resolve()
        self.logs.mkdir(parents=True, exist_ok=True)
        self.run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S') + '-' + uuid.uuid4().hex[:12]
        self.root = self.logs / 'runs' / self.run_id
        self.root.mkdir(parents=True)
        self.started = time.monotonic()
        self.manifest = dict(schema='pcb-run-v3', run_id=self.run_id, kind=run_kind,
                             started_at=utc_now(), timezone='UTC', python=platform.python_version(),
                             pid=os.getpid(), inputs={})
        for label, path in [('spec', spec_path), ('candidate', candidate)]:
            path = Path(path)
            self.manifest['inputs'][label] = dict(path=str(path), exists=path.is_file(),
                sha256=sha256(path) if path.is_file() else None)
        self.write('manifest.json', self.manifest)
        self.event('run', 'STARTED')
        # Platform reward is a projection; historical rewards remain in each run.
        (self.logs/'reward.txt').unlink(missing_ok=True)
        atomic_json(self.logs/'latest.json', dict(run_id=self.run_id, status='RUNNING'))

    def path(self, relative):
        result = (self.root / relative).resolve()
        if not result.is_relative_to(self.root):
            raise ValueError('Evidence path escapes the run directory')
        return result

    def write(self, relative, value):
        path = self.path(relative)
        atomic_json(path, value)
        return path.relative_to(self.root).as_posix()

    def write_text(self, relative, value):
        """Persist a text artifact verbatim while preserving atomic writes."""
        if not isinstance(value, str):
            raise TypeError('Text evidence must be a string')
        path = self.path(relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + '.tmp-' + uuid.uuid4().hex)
        with temporary.open('w', encoding='utf-8', newline='\n') as stream:
            stream.write(value)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        return path.relative_to(self.root).as_posix()

    def event(self, stage, status, **detail):
        row = dict(time=utc_now(), elapsed_seconds=time.monotonic()-self.started,
                   stage=stage, status=status, **detail)
        with (self.root/'events.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False)+'\n')
            stream.flush()
            os.fsync(stream.fileno())

    @contextmanager
    def stage(self, name):
        started = time.monotonic()
        work = self.path(name)
        work.mkdir(parents=True, exist_ok=True)
        self.event(name, 'STARTED')
        try:
            yield work
        except BaseException as exc:
            self.event(name, 'INTERRUPTED' if isinstance(exc, (KeyboardInterrupt, SystemExit)) else getattr(exc,'evaluation_status','ERROR'),
                       error_type=type(exc).__name__, error=str(exc), duration_seconds=time.monotonic()-started)
            raise
        else:
            self.event(name, 'FINISHED', duration_seconds=time.monotonic()-started)

    def bind_trusted_inputs(self, root, relatives, code_dir):
        root = Path(root)
        self.manifest['trusted_inputs'] = {r:sha256(root/r) for r in sorted(set(relatives))}
        self.manifest['verifier_code'] = {p.name:sha256(p) for p in sorted(Path(code_dir).glob('*.py'))}
        self.write('manifest.json', self.manifest)

    def finish(self, report, complete=True):
        if report.get('score') not in (0, 1):
            (self.root/'reward.txt').unlink(missing_ok=True)
            (self.logs/'reward.txt').unlink(missing_ok=True)
        try:
            pack_probe_evidence(self.root)
        except Exception as exc:
            # Preserve raw diagnostics if archival fails; scoring is unchanged.
            self.write('probe-archive-error.json',dict(error_type=type(exc).__name__,error=str(exc)))
        report = dict(report, run_id=self.run_id, evidence_root=str(self.root))
        self.write('report.json', report)
        if report.get('score') in (0, 1):
            (self.root/'reward.txt').write_text(str(report['score'])+'\n', encoding='utf-8')
        self.event('run', 'FINISHED' if complete else 'INTERRUPTED', result=report['status'])
        artifacts = {p.relative_to(self.root).as_posix():dict(sha256=sha256(p), bytes=p.stat().st_size)
                     for p in sorted(self.root.rglob('*')) if p.is_file() and p!=self.root/'completion.json'}
        self.write('completion.json', dict(complete=complete, finished_at=utc_now(),
            elapsed_seconds=time.monotonic()-self.started, artifacts=artifacts))
        atomic_json(self.logs/'report.json', report)
        atomic_json(self.logs/'latest.json', dict(run_id=self.run_id, status=report['status'], complete=complete))
        if report.get('score') in (0, 1):
            (self.logs/'reward.txt').write_text(str(report['score'])+'\n', encoding='utf-8')
        return report
