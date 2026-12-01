#!/usr/bin/env python3
"""Controlled DRAT fixture: PHP(4,3), UNSAT but not unit-propagation refutable.

Purpose: measure the *exit-code* convention of the two pinned checkers on the
same kind of artifact, and show which exit values mean what.  A formula that is
already UP-refutable is deliberately avoided: drat-trim reports `s VERIFIED` for
such a formula with an empty or garbage proof, so it cannot distinguish
"the proof was checked" from "the formula was trivially inconsistent".

Everything is written under this member directory.
"""
import hashlib
import itertools
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
MINE = ROOT / '.ultramath/smx59ueb4/m4'
FIX = MINE / 'fixtures/exit-codes'
CADICAL = ROOT / 'tools/color-resolved-wallcc/bin/cadical-2.1.2'
DRAT = ROOT / 'tools/color-resolved-wallcc/bin/drat-trim'
LRAT = ROOT / '.ultramath/smx06hpp8/m5/.scratch/tools/lrat-trim-423194927df747528d5b7364806b5b77b2660c12/lrat-trim'


def var(p, h):
    return (p - 1) * 3 + h


def php(pigeons=4, holes=3):
    clauses = [[var(p, h) for h in range(1, holes + 1)] for p in range(1, pigeons + 1)]
    for h in range(1, holes + 1):
        for a, b in itertools.combinations(range(1, pigeons + 1), 2):
            clauses.append([-var(a, h), -var(b, h)])
    return clauses


def dimacs(clauses, nv):
    body = ''.join(' '.join(map(str, c)) + ' 0\n' for c in clauses)
    return f'p cnf {nv} {len(clauses)}\n' + body


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(argv):
    r = subprocess.run(argv, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)


def main():
    FIX.mkdir(parents=True, exist_ok=True)
    nv = 12
    cnf = FIX / 'php43.cnf'
    cnf.write_text(dimacs(php(), nv))
    cnf2 = FIX / 'php43-mutated.cnf'
    clauses2 = php()
    clauses2[0] = [1, 2]              # pigeon 1 loses hole 3: different formula
    cnf2.write_text(dimacs(clauses2, nv))
    sat = FIX / 'sat.cnf'
    sat.write_text('p cnf 2 2\n1 2 0\n-1 2 0\n')

    proof = FIX / 'php43.drat'
    rc, out = run([str(CADICAL), '--binary=false', str(cnf), str(proof)])
    assert rc == 20, (rc, out[-400:])
    raw = proof.read_bytes()
    (FIX / 'php43-truncated.drat').write_bytes(raw[: max(1, len(raw) // 2)])
    (FIX / 'empty.drat').write_bytes(b'')
    (FIX / 'garbage.drat').write_bytes(b'7 0\n')
    # A formula that IS unit-propagation refutable, to test the trivial-UNSAT caveat.
    trivial = FIX / 'trivial-unsat.cnf'
    trivial.write_text('p cnf 2 3\n1 0\n-1 2 0\n-2 0\n')

    rows = []

    def check(label, checker, cnfpath, proofpath, extra=()):
        rc, out = run([str(checker), str(cnfpath), str(proofpath), *extra])
        verdict = [l for l in out.splitlines() if l.startswith('s ') or 'ERROR' in l]
        rows.append({'label': label, 'checker': Path(checker).name,
                     'checker_sha256': sha(checker), 'cnf': cnfpath.name,
                     'cnf_sha256': sha(cnfpath), 'proof': proofpath.name,
                     'proof_bytes': (Path(proofpath).stat().st_size
                                     if Path(proofpath).exists() else None),
                     'exit': rc, 'verdict_lines': verdict[:3]})

    check('drat valid PHP(4,3)', DRAT, cnf, proof)
    check('drat truncated proof', DRAT, cnf, FIX / 'php43-truncated.drat')
    check('drat empty proof', DRAT, cnf, FIX / 'empty.drat')
    check('drat garbage proof', DRAT, cnf, FIX / 'garbage.drat')
    check('drat proof for other formula', DRAT, cnf2, proof)
    check('drat SAT formula + unsat proof', DRAT, sat, proof)
    check('drat missing proof file', DRAT, cnf, FIX / 'absent.drat')
    # trivial-UNSAT caveat: these two are the same check, one of which has no proof content
    check('drat TRIVIAL-unsat + empty proof', DRAT, trivial, FIX / 'empty.drat')
    check('drat TRIVIAL-unsat + garbage proof', DRAT, trivial, FIX / 'garbage.drat')
    if LRAT.is_file():
        check('lrat on a DRAT file', LRAT, cnf, proof)

    out = MINE / 'checks/exit-code-conventions.json'
    out.write_text(json.dumps({'fixture': 'PHP(4,3)', 'rows': rows}, indent=1) + '\n')
    for r in rows:
        print(f"{r['label']:34s} exit={r['exit']:>4}  {str(r['proof_bytes']):>7}B  "
              f"{' | '.join(r['verdict_lines'])[:60]}")
    print('\nfixtures:', FIX)
    print('sha256 php43.cnf', sha(cnf), 'php43.drat', sha(proof))


if __name__ == '__main__':
    sys.exit(main())
