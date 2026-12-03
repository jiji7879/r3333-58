"""Independent replay of the seven red-literal clauses m8 derived from first-full.cnf.

Each pin file is rebuilt here from bundle/first-full.cnf plus the negated clause as
unit clauses, compared byte-for-byte with the stored pin file, solved by kissat and
replayed with the trusted drat-trim (must print 's VERIFIED').
"""
import hashlib, itertools, json, subprocess, sys
from pathlib import Path

REPO = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
FULL = REPO/'.scratch/k58-131-2026-12-03/bundle/first-full.cnf'
M8 = REPO/'.ultramath/smx71kety/m8/work'
RES = M8/'results'
OUT = Path(__file__).resolve().parent
K = str(M8/'kissat-src/build/kissat')
DT = str(REPO/'.ultramath/smx2ohdb1/m6/bin/drat-trim')
sys.stdout.reconfigure(line_buffering=True)


def var(x, y, k=0):
    a, b = sorted((x, y))
    return 1 + k + 4*(a*(115-a)//2 + b-a-1)


def main():
    summary = json.loads((RES/'clauses_summary.json').read_text())
    raw = FULL.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == '0c89c4e6d65a95b4b872cf7c698539a04d05a2d88fdb3a2530a1bd27cb95d538', digest
    header, body = raw.split(b'\n', 1)
    h = header.split(); nv, nc = int(h[2]), int(h[3])
    print('first-full.cnf', digest, nv, nc)
    rows = []
    for rec in summary:
        c = rec['clause']
        # every literal must be a colour-0 (red) edge variable
        assert all(abs(l) == var(*[int(t) for t in (rec['edges'][i][:2])]) for i, l in enumerate(c))
        units = [-l for l in c]
        data = b'p cnf %d %d\n' % (nv, nc+len(units)) + body + \
               b''.join(('%d 0\n' % u).encode() for u in units)
        pin = OUT/f'g{rec["i"]}_pin.cnf'
        pin.write_bytes(data)
        d = hashlib.sha256(data).hexdigest()
        stored = RES/f'clause{rec["i"]}.pin.cnf'
        same = stored.read_bytes() == data
        proof = OUT/f'g{rec["i"]}.drat'
        r = subprocess.run([K, str(pin), str(proof)], capture_output=True, text=True)
        st = [l for l in (r.stdout+r.stderr).splitlines() if l.startswith('s ')]
        st = st[0][2:].strip() if st else 'NOSTATUS'
        assert st == 'UNSATISFIABLE', (rec['i'], st)
        v = subprocess.run([DT, str(pin), str(proof)], capture_output=True, text=True)
        txt = v.stdout + v.stderr
        verified = 's VERIFIED' in txt
        core = [l for l in txt.splitlines() if 'clauses in core' in l]
        print(f'  clause {rec["i"]}: len {len(c)} pin_sha {d[:16]} matches_stored {same} '
              f'solver {st} drat {verified} {core}')
        assert verified
        rows.append({'i': rec['i'], 'len': len(c), 'clause': c, 'pin_cnf_sha256': d,
                     'pin_matches_m8': same, 'solver': st, 'drat_verified': verified,
                     'drat_sha256': hashlib.sha256(proof.read_bytes()).hexdigest(),
                     'core_line': core[:1]})
    (OUT/'clauses_replay.json').write_text(json.dumps(
        {'first_full_sha256': digest, 'rows': rows}, indent=1)+'\n')
    print('all', len(rows), 'clauses DRAT-verified; wrote clauses_replay.json')


main()
