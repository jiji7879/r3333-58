#!/usr/bin/env python3
"""Losslessly archive one inactive Ultramath tree; prune only checked duplicates.

Run from the repository, or let the script locate it from this file.  The
archive includes ordinary files, directories, symlinks, metadata, solver
scratch, reports and proofs: there is no suffix or size selection.

Typical checked retirement (the checked DRAT pair must be named explicitly):

  python3 tools/lossless_ultramath_archive.py SWARM --prune \
    --formula m3/proofs/case.cnf --proof m3/proofs/case.drat

The archive/manifest/receipts live in .ultramath/campaign-archive/SWARM/.
Pruning re-reads and hashes every source file, refuses additions or changes,
and unlinks only manifest-listed entries.  A DRAT replay must return
's VERIFIED' before pruning.  Corrupted archives and changed sources abort.
"""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / '.ultramath' / 'campaign-archive'
SCHEMA = 'ultramath-lossless-tree-v1'
CHUNK = 8 * 1024 * 1024


def log(message):
    print(datetime.now(timezone.utc).isoformat(), message, flush=True)


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        while block := f.read(CHUNK):
            digest.update(block)
    return digest.hexdigest()


def require_source(name):
    if Path(name).name != name or not name.startswith('sm'):
        raise ValueError('name exactly one sm... Ultramath directory, not a path')
    source = ROOT / '.ultramath' / name
    if source.is_symlink() or not source.is_dir():
        raise ValueError(f'{source} is not an ordinary existing directory')
    return source


def relative_source(source):
    return source.relative_to(ROOT).as_posix()


def scan(source, hash_files=True):
    """Return path -> exact lstat/payload records without following links."""
    prefix = relative_source(source)
    root_stat = source.lstat()
    records = {prefix: {'path': prefix, 'type': 'directory',
                        'mode': stat.S_IMODE(root_stat.st_mode),
                        'mtime_ns': root_stat.st_mtime_ns,
                        'uid': root_stat.st_uid, 'gid': root_stat.st_gid}}

    def visit(directory, suffix=''):
        for entry in sorted(os.scandir(directory), key=lambda e: os.fsencode(e.name)):
            relative = suffix + entry.name
            path = ROOT / prefix / relative
            here = f'{prefix}/{relative}'
            st = entry.stat(follow_symlinks=False)
            base = {'path': here, 'mode': stat.S_IMODE(st.st_mode),
                    'mtime_ns': st.st_mtime_ns, 'uid': st.st_uid, 'gid': st.st_gid}
            if entry.is_symlink():
                base['type'] = 'symlink'
                base['target'] = os.readlink(path)
            elif entry.is_dir(follow_symlinks=False):
                base['type'] = 'directory'
                visit(path, relative + '/')
            elif entry.is_file(follow_symlinks=False):
                base['type'] = 'file'
                base['bytes'] = st.st_size
                base['blocks512'] = st.st_blocks
                if hash_files:
                    digest = sha256(path)
                    after = path.stat()
                    if (after.st_size, after.st_mtime_ns, after.st_ino) != (
                            st.st_size, st.st_mtime_ns, st.st_ino):
                        raise RuntimeError(f'source changed while hashing: {here}')
                    base['sha256'] = digest
            else:
                raise RuntimeError(f'unsupported non-file/directory/symlink: {here}')
            if here in records:
                raise RuntimeError(f'duplicate source path: {here}')
            records[here] = base
    visit(source)
    return records


def write_manifest(source, records, destination):
    from collections import Counter
    kinds = Counter(row['type'] for row in records.values())
    header = {'schema': SCHEMA, 'source': relative_source(source), 'source_name': source.name,
              'created_utc': datetime.now(timezone.utc).isoformat(),
              'entry_count': len(records), 'file_count': kinds['file'],
              'directory_count': kinds['directory'], 'symlink_count': kinds['symlink'],
              'logical_file_bytes': sum(r.get('bytes', 0) for r in records.values()),
              'allocated_file_bytes': sum(r.get('blocks512', 0) * 512 for r in records.values()),
              'note': 'Whole logical source tree. Not a proof-selection or mathematical-acceptance claim.'}
    temporary = Path(str(destination) + '.part')
    with gzip.open(temporary, 'wt', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps({'header': header}, sort_keys=True) + '\n')
        for name in sorted(records):
            f.write(json.dumps(records[name], sort_keys=True) + '\n')
    os.replace(temporary, destination)
    return header


def load_manifest(bundle):
    with gzip.open(bundle / 'manifest.jsonl.gz', 'rt', encoding='utf-8') as f:
        header = json.loads(f.readline())['header']
        if header['schema'] != SCHEMA:
            raise ValueError('unsupported manifest schema')
        records = {}
        for line in f:
            row = json.loads(line)
            if row['path'] in records:
                raise ValueError('duplicate manifest path')
            records[row['path']] = row
    if len(records) != header['entry_count']:
        raise ValueError('manifest entry count mismatch')
    return header, records


def run_checked(command, logfile=None):
    log('RUN ' + ' '.join(map(str, command)))
    with ((logfile.open('wb') if logfile else open(os.devnull, 'wb'))) as sink:
        result = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                stdout=sink, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f'command failed ({result.returncode}): {command}; see {logfile}')
    return result


def create_archive(source, bundle):
    archive = bundle / f'{source.name}.tar.zst'
    part = bundle / f'{source.name}.tar.zst.part'
    if archive.exists() or part.exists():
        raise FileExistsError(f'refusing to reuse/overwrite {archive} or {part}')
    log(f'creating {part}')
    tar_command = ['tar', '--sort=name', '--numeric-owner', '--format=posix',
                   '--pax-option=delete=atime,delete=ctime', '-cf', '-', relative_source(source)]
    zstd_command = ['zstd', '-q', '-6', '-T2', '--long=27', '-o', str(part)]
    with (bundle / 'archive-create.log').open('wb') as errors:
        producer = subprocess.Popen(tar_command, cwd=ROOT, stdout=subprocess.PIPE, stderr=errors)
        consumer = subprocess.Popen(zstd_command, cwd=ROOT, stdin=producer.stdout,
                                    stdout=errors, stderr=errors)
        assert producer.stdout is not None
        producer.stdout.close()
        producer_rc, consumer_rc = producer.wait(), consumer.wait()
    if producer_rc or consumer_rc:
        raise RuntimeError(f'archive failed tar={producer_rc} zstd={consumer_rc}; .part retained')
    os.replace(part, archive)
    log(f'archive written: {archive.stat().st_size:,} bytes; sha256={sha256(archive)}')


def member_metadata(member):
    if 'mtime' in member.pax_headers:
        mtime_ns = int(Decimal(member.pax_headers['mtime']) * 1_000_000_000)
    else:
        mtime_ns = int(member.mtime) * 1_000_000_000
    return {'mode': stat.S_IMODE(member.mode), 'mtime_ns': mtime_ns,
            'uid': member.uid, 'gid': member.gid}


def canonical_archive_name(name):
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or '\\' in name or '\0' in name:
        raise ValueError(f'unsafe archive member: {name!r}')
    normalized = path.as_posix()
    if normalized.startswith('./'):
        normalized = normalized[2:]
    return normalized.rstrip('/')


def stream_archive(bundle, select=None):
    """Stream a zstd tar once. Verify all members or extract selected files."""
    selection = dict(select or {})
    archive = bundle / f'{bundle.name}.tar.zst'
    process = subprocess.Popen(['zstd', '-dc', '--', str(archive)], cwd=ROOT,
                               stdout=subprocess.PIPE)
    seen = {}
    try:
        assert process.stdout is not None
        with tarfile.open(fileobj=process.stdout, mode='r|') as tar:
            for member in tar:
                name = canonical_archive_name(member.name)
                if name in seen:
                    raise ValueError(f'duplicate tar member {name}')
                seen[name] = member_metadata(member)
                if member.isdir():
                    kind = 'directory'
                elif member.issym():
                    kind = 'symlink'
                elif member.isfile():
                    kind = 'file'
                else:
                    raise ValueError(f'unsupported archive type {name}: {member.type!r}')
                seen[name].update(type=kind, size=member.size)
                if kind == 'symlink':
                    seen[name]['target'] = member.linkname
                elif kind == 'file':
                    digest = hashlib.sha256()
                    source = tar.extractfile(member)
                    assert source is not None
                    outputs = [selection.pop(name)] if name in selection else []
                    while block := source.read(CHUNK):
                        digest.update(block)
                        for sink in outputs:
                            sink.write(block)
                    for sink in outputs:
                        sink.close()
                    seen[name]['sha256'] = digest.hexdigest()
        rc = process.wait()
        if rc:
            raise RuntimeError(f'zstd decoding failed: {rc}')
        if selection:
            raise RuntimeError(f'archive members not found: {sorted(selection)}')
    finally:
        for sink in selection.values():
            sink.close()
        if process.poll() is None:
            process.kill()
            process.wait()
        process.stdout.close()
    return seen


def verify_archive(source, bundle):
    archive = bundle / f'{source.name}.tar.zst'
    archive_digest = sha256(archive)
    run_checked(['zstd', '-q', '-t', '--', str(archive)], bundle / 'zstd-integrity.log')
    header, records = load_manifest(bundle)
    log(f'streaming and hashing all {len(records):,} archive entries')
    seen = stream_archive(bundle)
    if set(seen) != set(records):
        raise RuntimeError(f'member set mismatch: missing={sorted(set(records)-set(seen))[:4]}, '
                           f'extra={sorted(set(seen)-set(records))[:4]}')
    for name, expected in records.items():
        actual = seen[name]
        meta = (actual['mode'], actual['mtime_ns'], actual['uid'], actual['gid'])
        wanted = (expected['mode'], expected['mtime_ns'], expected['uid'], expected['gid'])
        if meta != wanted or actual['type'] != expected['type']:
            raise RuntimeError(f'metadata/type mismatch: {name}: {actual} != {expected}')
        if expected['type'] == 'file':
            if actual['size'] != expected['bytes'] or actual['sha256'] != expected['sha256']:
                raise RuntimeError(f'payload mismatch: {name}')
        elif expected['type'] == 'symlink' and actual['target'] != expected['target']:
            raise RuntimeError(f'symlink target mismatch: {name}')
    receipt = {'schema': SCHEMA, 'status': 'PASS', 'source': relative_source(source),
               'archive': str(archive.relative_to(ROOT)), 'archive_sha256': archive_digest,
               'archive_bytes': archive.stat().st_size,
               'entries_stream_verified': len(seen), 'file_count': header['file_count'],
               'directory_count': header['directory_count'], 'symlink_count': header['symlink_count'],
               'logical_file_bytes': header['logical_file_bytes'],
               'zstd_integrity': True, 'streamed_file_hashes_match': True,
               'member_types_metadata_and_symlinks_match': True,
               'note': 'Validation of retained bytes and metadata, not of old partial solver results.'}
    (bundle / 'verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    log('archive integrity and full streamed content verification PASS')
    return receipt


def replay_proof(source, bundle, formula, proof, checker):
    receipt = json.loads((bundle / 'verification.json').read_text())
    if receipt['status'] != 'PASS':
        raise ValueError('proof replay requires a passing archive verification')
    if sha256(bundle / f'{source.name}.tar.zst') != receipt['archive_sha256']:
        raise ValueError('archive changed since verification')
    _, records = load_manifest(bundle)
    prefix = relative_source(source) + '/'
    paths = {'formula': prefix + formula, 'proof': prefix + proof}
    for kind, name in paths.items():
        if records.get(name, {}).get('type') != 'file':
            raise ValueError(f'{kind} is not a regular archived file: {name}')
    workspace = ROOT / '.scratch' / 'ultramath-archive-replays' / source.name
    if workspace.exists():
        raise FileExistsError(f'replay workspace already exists: {workspace}')
    workspace.mkdir(parents=True)
    outputs = {}
    for target, original in [('input.cnf', paths['formula']), ('input.drat', paths['proof'])]:
        outputs[original] = (workspace / target).open('xb')
    log(f'rehydrating the selected proof from the archive into {workspace}')
    seen = stream_archive(bundle, outputs)
    for original in paths.values():
        if seen[original]['sha256'] != records[original]['sha256']:
            raise RuntimeError(f'rehydrated hash mismatch: {original}')
    cnf, drat = workspace / 'input.cnf', workspace / 'input.drat'
    checker_path = (ROOT / checker).resolve() if not Path(checker).is_absolute() else Path(checker)
    if not checker_path.is_file():
        raise FileNotFoundError(checker_path)
    command = [str(checker_path), str(cnf), str(drat), '-t', '120']
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=180)
    (bundle / 'drat-replay.log').write_text(result.stdout)
    if result.returncode != 0 or 's VERIFIED' not in result.stdout.splitlines():
        raise RuntimeError(f'archived DRAT replay not VERIFIED: exit {result.returncode}; see drat-replay.log')
    result_data = {'status': 'PASS', 'formula': paths['formula'], 'proof': paths['proof'],
                   'formula_sha256': sha256(cnf), 'proof_sha256': sha256(drat),
                   'checker': str(checker_path), 'checker_sha256': sha256(checker_path),
                   'command': command, 'exit': result.returncode, 'drat_result': 's VERIFIED',
                   'warnings_option_used': False,
                   'temporary_rehydration': str(workspace.relative_to(ROOT))}
    (bundle / 'drat-replay.json').write_text(json.dumps(result_data, indent=2) + '\n')
    shutil.rmtree(workspace)
    log('rehydrated DRAT replay PASS (without -w)')
    return result_data


def compare_sources(records, current, require_empty=False):
    if set(records) != set(current):
        raise RuntimeError(f'source membership changed: added={sorted(set(current)-set(records))[:5]}, '
                           f'removed={sorted(set(records)-set(current))[:5]}')
    keys = ('type', 'mode', 'mtime_ns', 'uid', 'gid')
    for name, expected in records.items():
        actual = current[name]
        for key in keys + (('bytes', 'sha256') if expected['type'] == 'file' else
                           ('target',) if expected['type'] == 'symlink' else ()):
            if actual[key] != expected[key]:
                raise RuntimeError(f'source {key} changed before pruning: {name}; NOTHING pruned')


def retire_source(source, bundle):
    verification = json.loads((bundle / 'verification.json').read_text())
    replay = json.loads((bundle / 'drat-replay.json').read_text())
    if verification['status'] != 'PASS' or replay['status'] != 'PASS':
        raise ValueError('retirement requires passing archive and proof receipts')
    if sha256(bundle / f'{source.name}.tar.zst') != verification['archive_sha256']:
        raise ValueError('archive hash no longer matches verified archive')
    header, records = load_manifest(bundle)
    if header['source'] != relative_source(source):
        raise ValueError('manifest names another source')
    log('re-hashing every source file immediately before duplicate retirement')
    compare_sources(records, scan(source, hash_files=True))
    files_removed = 0
    for name, row in sorted(records.items(), key=lambda kv: kv[0], reverse=True):
        if row['type'] not in ('file', 'symlink'):
            continue
        path = ROOT / name
        st = path.lstat()
        if row['type'] == 'file' and (st.st_size != row['bytes'] or sha256(path) != row['sha256']):
            raise RuntimeError(f'file changed after pre-prune check; not unlinked: {name}')
        if row['type'] == 'symlink' and (not path.is_symlink() or os.readlink(path) != row['target']):
            raise RuntimeError(f'link changed after pre-prune check; not unlinked: {name}')
        path.unlink()
        files_removed += 1
    # Deepest first, only empty known directories. No recursive deletion.
    for name, row in sorted(records.items(), key=lambda kv: kv[0].count('/'), reverse=True):
        if row['type'] == 'directory':
            (ROOT / name).rmdir()
    if source.exists():
        extras = [str(p.relative_to(ROOT)) for p in source.rglob('*')]
        raise RuntimeError(f'not all originals retired: {extras[:8]}; archive remains intact')
    receipt = {'status': 'PASS', 'source': relative_source(source),
               'archive': verification['archive'], 'archive_sha256': verification['archive_sha256'],
               'files_and_symlinks_unlinked': files_removed,
               'source_pre_prune_fully_rehashed': True, 'source_absent_after': True,
               'restore_from_repository_root': f"zstd -dc {verification['archive']} | tar -x",
               'verify_again': f'python3 tools/lossless_ultramath_archive.py {source.name} --verify-only',
               'note': 'Only manifest-listed validated duplicates were removed. No suffix selection; no raw-proof exclusion.'}
    (bundle / 'retirement.json').write_text(json.dumps(receipt, indent=2) + '\n')
    log(f'source retired: {files_removed:,} file/link duplicates removed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', help='exact sm... directory under .ultramath')
    parser.add_argument('--verify-only', action='store_true', help='recheck the archive after source retirement')
    parser.add_argument('--prune', action='store_true', help='remove source only after all checks and explicit DRAT replay')
    parser.add_argument('--formula', help='CNF path relative to the source directory')
    parser.add_argument('--proof', help='DRAT path relative to the source directory')
    parser.add_argument('--checker', default='.ultramath/smx2ohdb1/m6/bin/drat-trim')
    args = parser.parse_args()
    os.chdir(ROOT)
    bundle = STORE / args.source
    if args.verify_only:
        verify_archive(ROOT / '.ultramath' / args.source, bundle)
        return
    source = require_source(args.source)
    if bundle.exists():
        raise FileExistsError(f'bundle already exists, refusing to overwrite: {bundle}')
    bundle.mkdir(parents=True)
    log(f'indexing {source.relative_to(ROOT)}')
    records = scan(source, hash_files=True)
    header = write_manifest(source, records, bundle / 'manifest.jsonl.gz')
    log(f'manifest PASS: {header}')
    create_archive(source, bundle)
    verify_archive(source, bundle)
    if args.prune:
        if not args.formula or not args.proof:
            raise ValueError('--prune also requires --formula and --proof')
        replay_proof(source, bundle, args.formula, args.proof, args.checker)
        retire_source(source, bundle)
    retirement = bundle / 'retirement.json'
    if retirement.exists():
        free_after = shutil.disk_usage(ROOT).free
        log(f'filesystem free now {free_after:,} bytes; '
            'compare with the command-start df for a concurrent-session-inclusive change')
    log('DONE: ' + str(bundle.relative_to(ROOT)))


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        log(f'FAILED (no unverified blanket deletion): {type(error).__name__}: {error}')
        raise
