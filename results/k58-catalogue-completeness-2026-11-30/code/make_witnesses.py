#!/usr/bin/env python3
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(HERE / 'lib'))
import cgraph
import mc

CAT = REPO / 'research/k58-row-00457a253b04/K58-row-handoff/catalogue'
out = {}
for n in (14, 15, 16):
    allc = [cgraph.CG.from_string(line.strip())
            for path in sorted((HERE / 'work' / f'n{n}').glob('colourings_*.txt'))
            for line in path.read_text().splitlines() if line.strip()]
    assert all(g.good(maxdeg=5) for g in allc)
    reps, class_count = cgraph.classes(allc)
    cat = [cgraph.CG.from_matrix(m) for m in mc.load(CAT / f'r333_{n}.mc', n)]
    cat_reps, cat_classes = cgraph.classes(cat)
    assert (len(allc), class_count, len(cat), cat_classes) == {
        14: (1562, 115, 115, 115), 15: (72, 2, 2, 2), 16: (72, 2, 2, 2)}[n]
    missing = [g.string() for g in cat if not any(cgraph.iso(g, r) for r in reps)]
    extra = [r.string() for r in reps if not any(cgraph.iso(r, g) for g in cat)]
    assert not missing and not extra
    entries = []
    for i, g in enumerate(cat):
        sigma, pi = next(cgraph.iso(g, r) for r in reps if cgraph.iso(g, r) is not None)
        rep = next(r for r in reps if cgraph.iso(g, r) is not None)
        assert all(pi[g.colour(a, b)] == rep.colour(sigma[a], sigma[b])
                   for a in range(n) for b in range(a + 1, n))
        entries.append({'catalogue_entry': i, 'class_rep': rep.string(),
                        'sigma': sigma, 'pi': list(pi), 'edge_pairs_checked': n * (n - 1) // 2})
    out[str(n)] = {'colourings': len(allc), 'classes': class_count,
                   'catalogue_entries': len(cat), 'catalogue_classes': cat_classes,
                   'missing': missing, 'extra': extra, 'witnesses': entries}
(ROOT / 'catalogue-witnesses.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({n: {k: v[k] for k in ('colourings', 'classes', 'catalogue_entries', 'catalogue_classes')}
                  for n, v in out.items()}, indent=2))
