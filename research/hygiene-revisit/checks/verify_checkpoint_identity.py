#!/usr/bin/env python3
"""Recompute the 21-Nov checkpoint / regenerated-evidence identity boundary.

This performs no SAT or DRAT computation. It checks, from the original case index
and current raw certificate bytes, which cases `verify_parallel.py` would replay,
and that the independently regenerated input bytes are the checkpoint input.
"""
import collections, gzip, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
INDEX = ROOT / 'release/2026-11-21-checkpoint/cases.jsonl.gz'
EVIDENCE = ROOT / '.scratch/k58/work/evidence'
BUNDLE = ROOT / '.scratch/k58'
sys.path.insert(0, str(BUNDLE))
import cover_evidence as ce

def is_sha256(s):
    return isinstance(s, str) and len(s) == 64 and all(c in '0123456789abcdef' for c in s)

def sha_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

rows = {}
with gzip.open(INDEX, 'rt', encoding='utf8') as f:
    for line in f:
        if not line or line.startswith('#'): continue
        row = json.loads(line)
        assert row['id'] not in rows, 'duplicate case index id'
        rows[row['id']] = row
ledger = {r['id']: r for r in ce.records(BUNDLE / 'case-ledger.jsonl.gz')}
records = []
non_checkpoint = []
for marker in sorted(EVIDENCE.glob('[0-9a-f][0-9a-f]/*/verified.json')):
    cid = marker.parent.name
    old, ev = rows[cid], json.loads(marker.read_text())
    assert ev['id'] == cid
    # Other sessions can retain newly solved formulas for rows still OPEN at the
    # historical checkpoint. They are not checkpoint-identical evidence.
    if old['status'] != 'CERTIFIED':
        non_checkpoint.append({'id': cid, 'checkpoint_status': old['status']})
        continue
    assert marker.relative_to(EVIDENCE).as_posix() == old['receipt']['path']
    assert is_sha256(ev['checker_sha256'])
    chunks = ce.formula_chunks(ledger[cid], ev['recipe'])
    regenerated = ce.formula_id(chunks)
    assert regenerated['sha256'] == ev['input']['sha256'], 'marker / regenerated CNF mismatch'
    assert regenerated['bytes'] == ev['input']['bytes']
    h, count = hashlib.sha256(), 0
    with gzip.open(marker.parent / 'certificate.drat.gz', 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b); count += len(b)
    assert h.hexdigest() == ev['drat']['sha256'] and count == ev['drat']['bytes']
    rec = {'id': cid,
           'input_match': regenerated['sha256'] == old['input']['sha256'] and
                          regenerated['bytes'] == old['input']['bytes'],
           'proof_match': h.hexdigest() == old['proof']['sha256'] and
                          count == old['proof']['bytes'],
           'local_receipt_match': sha_file(marker) == old['receipt']['sha256'],
           'old_recipe': old['recipe'], 'current_recipe': ev['recipe'],
           'checker_sha256': ev['checker_sha256']}
    records.append(rec)
# Checker identity is a point under audit, not a hard-coded magic value.
checker_h = sha_file(ROOT / '.scratch/satcheck/bin/drat-trim')
ids = [r['id'] for r in records if r['input_match'] and r['proof_match']]
requested = [s.strip() for s in (ROOT / '.ultramath/smx59ueb4/m1/out/replay_ids_all82.txt').read_text().splitlines() if s.strip()]
summary = {'index_sha256': sha_file(INDEX), 'checkpoint_status_counts': collections.Counter(r['status'] for r in rows.values()),
           'local_evidence': len(records), 'exact_input_and_proof': len(ids),
           'input_match': sum(r['input_match'] for r in records), 'proof_match': sum(r['proof_match'] for r in records),
           'receipt_match': sum(r['local_receipt_match'] for r in records),
           'mismatched_recipes': [{'id':r['id'],'old':r['old_recipe'],'current':r['current_recipe']} for r in records if not r['input_match']],
           'pin_checker_sha256': checker_h,
           'recorded_checker_matches': all(r['checker_sha256'] == checker_h for r in records),
           'not_checkpoint_certified': non_checkpoint,
           'selection_reproduced': requested == ids,
           'unique_selected_ids': len(set(ids)) == len(ids)}
assert summary['selection_reproduced'] and len(ids) == 82 and len(records) == 87, 'checkpoint boundary changed'
json.dump({'summary': summary, 'records': records}, sys.stdout, indent=1)
print()
