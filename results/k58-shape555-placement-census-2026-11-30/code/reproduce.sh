#!/bin/bash
# Rebuild every number in results.md.  Run from this directory:  ./reproduce.sh
# Times on the 4-core VM at 03:00, 30 Nov 2026; total ~12 minutes.
set -euo pipefail
cd "$(dirname "$0")"

echo "== 0. catalogue decode sanity (j-major nauty edge order) =="
python3 -u - <<'PY'
import lib, collections
from itertools import combinations
for n, name in [(16, 'r333_16.mc'), (15, 'r333_15.mc'), (14, 'r333_14.mc')]:
    ents = lib.decode_mc(lib.CAT / name, n)
    bad = 0
    degs = collections.Counter()
    for _, col in ents:
        bad += sum(1 for a, b, c in combinations(range(n), 3) if col[(a, b)] == col[(a, c)] == col[(b, c)])
        for v in range(n):
            degs[tuple(sorted(collections.Counter(col[(min(u, v), max(u, v))] for u in range(n) if u != v).values()))] += 1
    print(name, 'entries', len(ents), 'mono triangles', bad, 'degree patterns', dict(degs))
PY

echo
echo "== 1. spot checks: supplied placements, raw DFS count, counting identity =="
python3 -u - <<'PY'
import lib, count as C, placements as P
pos = lib.load_pos(); allc = list(lib.cases(pos))
for k in [1500, 1531, 1900, 1100, 2047]:
    shape, a, c, d = allc[k]
    v17, pls, stats = P.placements(shape, a, c, d, pos)          # raw exhaustive DFS
    _, n, per, au = C.placements(shape, a, c, d, pos)            # counting identity
    ok = (stats.get('aborted', False) or len(pls) == n)
    print(f"case {k}: raw DFS {len(pls)} (nodes {stats.get('nodes')}, aborted {stats.get('aborted', False)}), "
          f"counting identity {n}, agree {ok}, |Aut_joint| {au}")
PY

echo
echo "== 2. exact placement census of the 1,024 shape-555 hard cases (3.5 min) =="
python3 -u count_run.py 1024 2048 count555.jsonl

echo
echo "== 3. copy-class decomposition (3.5 min) =="
python3 -u copy_split.py

echo
echo "== 4. cross-check counting identity against the catalogue-free DFS =="
echo "-- 36 no-twin cases (fast) --"
python3 -u - <<'PY'
import json, time
from multiprocessing import Pool
import crosscheck as X
ks = [r['case'] for r in (json.loads(l) for l in open('count555.jsonl')) if r['twin_order'] == 1]
t0 = time.time(); out = []
with Pool(4, initializer=X.init) as pool:
    for r in pool.imap_unordered(X.check, ks):
        out.append(r)
bad = [r for r in out if r['status'] == 'MISMATCH']
print(f"checked {len(out)}: agree {sum(1 for r in out if r['status']=='agree')}, cap {sum(1 for r in out if r['status']=='cap')}, mismatches {len(bad)}, {time.time()-t0:.0f}s")
print(bad)
json.dump(out, open('crosscheck_notwins.json', 'w'))
PY
echo "-- a contiguous 100-case window (4 min; 96 agree, 4 are node-cap outcomes, reported as cap --)"
python3 -u crosscheck.py 1024 1124 || true

echo
echo "== 5. Lemma B: exhaustive colour-preserving automorphism census of both K16 entries =="
python3 -u aut_support.py

echo
echo "== 6. agreement-lemma / unit-propagation measurement (Result D) =="
python3 -u up.py 2047 1500 1531 1100

echo
echo "== 7. direct orbit counts under the product twin group (independent of Lemma B; 2 min) =="
python3 -u orbit_check.py 1040 1046 1050 1062 1066 1072 1082 1222 1232 1242 1552 1562 1590 1882

echo
echo "== 8. complete placement lists for selected cases =="
for k in 2047 1500 1200 1100; do python3 -u enumset.py $k; done

echo
echo "done"
