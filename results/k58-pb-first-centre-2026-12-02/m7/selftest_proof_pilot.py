#!/usr/bin/env python3
"""Fast, entirely synthetic controls for proof_pilot.py; never builds K58."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import shlex
import subprocess
import sys
import time

import proof_pilot as pilot


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('do not disable self-test assertions')
    out = args.out.resolve()
    if out.exists():
        raise RuntimeError(f'refusing to reuse {out}')
    if not pilot.inside(out, pilot.HERE):
        raise RuntimeError('self-test output must stay in m7')
    out.mkdir(parents=True)
    start = time.monotonic()
    (out / 'xor.cnf').write_text('p cnf 2 4\n1 2 0\n-1 2 0\n1 -2 0\n-1 -2 0\n')
    (out / 'sat.cnf').write_text('p cnf 2 1\n1 2 0\n')
    rng = random.Random(580158)
    clauses = []
    while len(clauses) < 650:
        clauses.append([v if rng.getrandbits(1) else -v
                        for v in rng.sample(range(1, 151), 3)])
    with (out / 'rand150.cnf').open('w') as stream:
        stream.write('p cnf 150 650\n')
        for clause in clauses:
            stream.write(' '.join(map(str, clause)) + ' 0\n')

    checks = []
    def invoke(name, cnf, extra=(), expect_rc=0, wrong_hash=False):
        target = out / f'run-{name}'
        expected = '0' * 64 if wrong_hash else sha(out / cnf)
        command = [sys.executable, str(pilot.HERE / 'proof_pilot.py'), '--control',
                   '--seconds', '5', '--check-seconds', '5', '--poll-seconds', '0.02',
                   '--cnf', str(out / cnf), '--expect-sha256', expected,
                   '--out', str(target), *map(str, extra)]
        run = subprocess.run(command, capture_output=True, text=True, timeout=20)
        (out / f'{name}.stdout').write_text(run.stdout)
        (out / f'{name}.stderr').write_text(run.stderr)
        assert run.returncode == expect_rc, (name, run.returncode, run.stdout, run.stderr)
        return target, run

    target, _ = invoke('xor-verified', 'xor.cnf')
    receipt = json.loads((target / 'receipt.json').read_text())
    assert receipt['verified_unsat'] is True
    replay = receipt['strict_replay']
    assert replay['returncode'] == 0 and replay['status_lines'] == ['s VERIFIED']
    assert replay['proof_file_bytes_read'] == [receipt['raw_proof']['bytes']]
    assert replay['zero_RAT_in_core'] and replay['zero_warning_or_error_output']
    checks.append({'name': 'UNSAT full raw DRAT strict replay', 'passed': True})

    target, _ = invoke('sat-not-evidence', 'sat.cnf')
    receipt = json.loads((target / 'receipt.json').read_text())
    assert receipt['solver']['status'] == 'SAT' and not receipt['verified_unsat']
    assert not (target / 'raw.drat').exists()
    checks.append({'name': 'SAT is not UNSAT and proof is removed', 'passed': True})

    target, _ = invoke('open-not-evidence', 'rand150.cnf', ['--conflicts', '1'])
    receipt = json.loads((target / 'receipt.json').read_text())
    assert receipt['solver']['status'] == 'OPEN' and not receipt['verified_unsat']
    assert not (target / 'raw.drat').exists()
    checks.append({'name': 'conflict-capped OPEN is not UNSAT and partial proof is removed',
                   'passed': True})

    target, _ = invoke('proof-cap', 'xor.cnf', ['--max-proof-bytes', '1'])
    receipt = json.loads((target / 'receipt.json').read_text())
    assert receipt['solver']['returncode'] != 20 and not receipt['verified_unsat']
    assert not (target / 'raw.drat').exists()
    checks.append({'name': 'proof file cap cannot yield a refutation', 'passed': True})

    target, _ = invoke('wrong-sha', 'xor.cnf', expect_rc=1, wrong_hash=True)
    assert not target.exists()
    checks.append({'name': 'wrong target SHA rejected before output/solve', 'passed': True})

    # Strictly truncate in the middle of the final empty-addition command.
    # Some proper prefixes ending at command boundaries are valid shorter proofs,
    # so an indiscriminate "all prefixes must fail" test would be wrong.
    full = out / 'run-xor-verified/raw.drat'
    raw = full.read_bytes()
    bad = out / 'mid-command.drat'
    bad.write_bytes(raw[:-1])
    checker = pilot.HERE.parents[2] / 'tools/color-resolved-wallcc/bin/drat-trim'
    replay = pilot.strict_replay(checker, out / 'xor.cnf', bad, 5,
                                 out / 'mid-command.log')
    assert not replay['strict_accepted']
    checks.append({'name': 'mid-command truncated proof rejected by strict predicate',
                   'passed': True})

    missing = subprocess.run([sys.executable, str(pilot.HERE / 'proof_pilot.py'),
                              '--cnf', str(out / 'xor.cnf'), '--expect-sha256', sha(out / 'xor.cnf'),
                              '--out', str(out / 'must-not-run')], capture_output=True, text=True)
    assert missing.returncode != 0 and not (out / 'must-not-run').exists()
    checks.append({'name': 'production without approval is rejected', 'passed': True})

    summary = {'schema': 'k58-pb58-proof-pilot-selftest/v1', 'all_passed': True,
               'checks': checks, 'check_count': len(checks),
               'wall_seconds': time.monotonic() - start,
               'scope': 'synthetic tiny CNF controls only; no K58 generation or solve',
               'proof_pilot_sha256': sha(pilot.HERE / 'proof_pilot.py'),
               'cadical_sha256': sha(checker.parent / 'cadical-2.1.2'),
               'drat_trim_sha256': sha(checker)}
    (pilot.HERE / 'selftest-summary.json').write_text(
        json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
