#!/usr/bin/env python3
"""Driver that produced audit_templates.json (the table of proof.md section 5).
Run from this directory:  python3 audit_run.py
"""
import audit_templates as A, json

U16, T16 = A.k16('U'), A.k16('T')
res = {}
for name, M, n in [('U16', U16, 16), ('T16', T16, 16)]:
    d = A.degs(M, n)
    res[name] = dict(mono_tri=A.bad_tri(M, n), edges=A.colour_class_data(M, n),
                     profiles=sorted(set(tuple(sorted(x)) for x in d)),
                     k=None, mono4=A.mono4(M, n), aut=A.aut_order(M, n))
U15 = [r[:15] for r in U16[:15]]
T15 = [r[:15] for r in T16[:15]]
for name, M in [('U15', U15), ('T15', T15)]:
    d = A.degs(M, 15)
    res[name] = dict(mono_tri=A.bad_tri(M, 15), edges=A.colour_class_data(M, 15),
                     profiles=sorted(set(tuple(sorted(x)) for x in d)),
                     k=[sum(1 for v in range(15) if d[v][c] == 4) for c in range(3)],
                     mono4=A.mono4(M, 15), aut=A.aut_order(M, 15))
for name, M in [('U15', U15), ('T15', T15)]:
    res[name + '_common_nbhd'] = A.common_nbhd_sizes(M, 15)
res['U15_iso_T15'] = A.iso_colourings(U15, T15, 15)
res['U16_iso_T16'] = A.iso_colourings(U16, T16, 16)
res['T16_deletions'] = sorted({(A.iso_colourings([[T16[i][j] for j in range(16) if j != v]
                                                  for i in range(16) if i != v], U15, 15),
                                A.iso_colourings([[T16[i][j] for j in range(16) if j != v]
                                                  for i in range(16) if i != v], T15, 15))
                               for v in range(16)})
res['U16_deletions'] = sorted({(A.iso_colourings([[U16[i][j] for j in range(16) if j != v]
                                                  for i in range(16) if i != v], U15, 15),
                                A.iso_colourings([[U16[i][j] for j in range(16) if j != v]
                                                  for i in range(16) if i != v], T15, 15))
                               for v in range(16)})
json.dump(res, open('audit_templates.json', 'w'), indent=1, default=str)
for k, v in res.items():
    print(k, v)
