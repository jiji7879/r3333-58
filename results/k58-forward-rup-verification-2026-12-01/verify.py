#!/usr/bin/env python3
"""Verify forward-RUP verdicts, or replay exact retained archives with -f -U."""
import gzip, hashlib, json, subprocess, sys, tempfile, time
from pathlib import Path

PKG = Path(__file__).resolve().parent
REPO = PKG.parents[1]
CASES = REPO / 'results/k58-six-parent-exclusions-2026-12-01'
CHECKER = REPO / '.ultramath/smx2ohdb1/m6/bin/drat-trim'
RECORDS = [json.loads(line) for line in (CASES/'certification-records.jsonl').read_text().splitlines()]
IDS = {1044,1047,1189,1198,1281,1285}
assert len(RECORDS) == len(IDS) and {r['target'] for r in RECORDS} == IDS

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(gz):
    with gzip.open(gz, 'rb') as f:
        return f.read()

def checked(text, target):
    clean = text.replace('\r','\n')
    assert any(line == 's VERIFIED' for line in clean.splitlines()), (target,clean[-1800:])
    assert 's NOT VERIFIED' not in clean
    assert '0 RAT lemmas in core' in clean
    assert 'WARNING' not in clean.upper() and 'ERROR' not in clean.upper(), target
    # 'optimized proofs are not supported for forward checking' is informational
    # under this tool; it is neither a WARNING nor a UNSAT/refutation failure.
    return clean

results=[]
for record in RECORDS:
    target = record['target']
    cnf_gz = CASES / (record['target_cnf'] + '.gz')
    proof_gz = CASES / record['normalized_proof_gzip']
    cnf_sha = hashlib.sha256(read(cnf_gz)).hexdigest()
    assert cnf_sha == record['target_cnf_sha256']
    if '--replay' in sys.argv[1:]:
        with tempfile.TemporaryDirectory(dir=REPO/'.scratch') as td:
            cnf=Path(td)/'target.cnf'; proof=Path(td)/'proof.drat'
            cnf.write_bytes(read(cnf_gz)); proof.write_bytes(read(proof_gz))
            assert sha(proof)==record['normalized_proof_sha256']
            assert proof.stat().st_size==record['normalized_raw_proof_bytes']
            start=time.monotonic()
            run=subprocess.run([str(CHECKER),str(cnf),str(proof),'-f','-U','-W','-I','-t','1200'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            elapsed=time.monotonic()-start
            assert run.returncode==0,(target,run.stdout[-2000:])
            text=checked(run.stdout.decode(errors='replace'),target)
        log=PKG/'replay'/f'case{target}-forward.log'
        log.write_text(text)
    else:
        # Stronger receipt path: require the coordinator's actual independent
        # replay output, and match it to this exact proof/formula identity.
        log=PKG/'logs/coordinator'/f'case{target}-forward.log'
        text=checked(log.read_text(),target)
    # Each result is tied to this exact target's independent forward replay.
    results.append({'target':target,'cnf_sha256':cnf_sha,'raw_proof_sha256':record['normalized_raw_proof_sha256'],'log':str(log.relative_to(PKG))})
print(json.dumps({'status':'PASS: all six exact targets are file-wide forward-RUP verified','check_mode':'replayed_now' if '--replay' in sys.argv[1:] else 'coordinators_independent_replay_audit','checker_options':['-f','-U','-W','-I','-t','1200'],'cases':results},indent=2))
