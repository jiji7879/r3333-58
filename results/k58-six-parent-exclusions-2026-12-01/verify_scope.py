#!/usr/bin/env python3
import gzip, hashlib, json, re
from pathlib import Path
pkg=Path(__file__).resolve().parent
ids={1044,1047,1189,1198,1281,1285}
records=[json.loads(line) for line in (pkg/'certification-records.jsonl').read_text().splitlines()]
assert {r['target'] for r in records}==ids
folder=pkg.parent.parent/'results/k58-pin-node-closures-2026-11-30'
old=set()
for name in ('rup58754.json','ac40425.json','direct18.json','bare-core-222.json','new-cases.json'):
    old.update(json.loads((folder/name).read_text()))
old.update({13319,63495})
old.update(json.loads((pkg.parent.parent/'results/k58-new-hard-parents-2026-11-30/new-cases.json').read_text()))
old.update({1634,1166,1825,1828})
assert len(old)==65790 and not old & ids
for r in records:
    target=r['target']
    gz=pkg/r['normalized_proof_gzip']
    h=hashlib.sha256()
    with gzip.open(gz,'rb') as f: data=f.read()
    with gzip.open(pkg/(r['target_cnf'] + '.gz'),'rb') as f:
        target_raw=f.read()
    assert hashlib.sha256(target_raw).hexdigest()==r['target_cnf_sha256']
    assert len(data)==r['normalized_raw_proof_bytes']
    assert hashlib.sha256(data).hexdigest()==r['normalized_raw_proof_sha256']
    assert hashlib.sha256(gz.read_bytes()).hexdigest()==r['normalized_proof_gzip_sha256']
    assert r['target_cnf_sha256'] in (pkg/'proof.md').read_text()
    log=(pkg/'independent-replays'/f'case{target}-final-replay.log').read_text()
    assert 's VERIFIED' in log and '0 RAT lemmas in core' in log
    assert 'returncode=0' in log and 'detected empty clause' in log
    assert 'WARNING' not in log.upper() and 'ERROR' not in log.upper()
    assert r['target_checker_options']==['-p','-U','-W','-I','-t','1200']
    print(f'{target}: exact normalized archive, independent replay receipt, strict flags PASS')
assert 's NOT VERIFIED' in (pkg/'transport-logs/case1044-from14356.log').read_text()
status=json.loads((pkg/'status.json').read_text())
assert set(status['new_distinct_parent_ids'])==ids
assert len(old|ids)==status['current_second_sender_exclusions']==65796
assert 94528-len(old|ids)==status['effective_cases_remaining']==28732
assert 8128-status['current_direct_hard_parent_closures']==status['open_hard_parents']==8055
assert status['frozen_cover']=={'CERTIFIED':101594,'OPEN':11585,'unchanged':True}
print('PASS: exact disjoint six-ID delta, 65,796 / 28,732 / 8,055 / 73 closures')
print('PASS: frozen cover unchanged. No semantic donor-transfer theorem used for acceptance.')
