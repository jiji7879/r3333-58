#!/usr/bin/env python3
"""Independent structural replay of either emitted representative CNF. No solving."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

H = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--fixed", action="store_true", help="audit fixed24 orientation 0/U instead of rotated36 orientation 12/U")
args = ap.parse_args()
P = H / ("near199_62_fixed00_U.cnf" if args.fixed else "near199_62_o12_U.cnf")
B = H.parent / "m2/near_1500_x18_199_62.cnf"
EXPECTED_SHA = "cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f" if args.fixed else "0c607cf4ef782e6e9f68fb3b7f008c0752fe774169cad8deed0f71bf26a0aaa5"
ARM_COLOUR = 2 if args.fixed else 3
PALETTE = [c for c in range(4) if c != ARM_COLOUR]
HOSTS = [2,4,5,8,9,10,11,13,14,15,19,20,21,22,23,24,25,26,27,28,29,
         30,31,33,34,38,39,40,41,42,43,49,50,51,52,53,54,55,56,57]
DC = (0,0,1,1,2,2,2,1,0,2,0,1,0,1,2,0)
EDGES = list(itertools.combinations(range(58), 2))
EI = {e:i for i,e in enumerate(EDGES)}
def var(a,b,c): return 4*EI[min(a,b),max(a,b)] + c + 1
def tc(i,j): return DC[i^j]
def M(i,j): return 18030 + 40*i + j

raw = P.read_bytes()
new = [tuple(map(int,s.split()[:-1])) for s in raw.decode().splitlines()[1:]]
base_lines = B.read_text().splitlines()
new_lines = raw.decode().splitlines()
assert len(new_lines) == 350112
assert new_lines[0] == "p cnf 18629 350111"
assert len(new) == 350111
assert new_lines[1:169795] == base_lines[1:169795], "original near prefix differs"
assert all(s.endswith(" 0") for s in new_lines[1:])
assert hashlib.sha256(raw).hexdigest() == EXPECTED_SHA
assert hashlib.sha256(B.read_bytes()).hexdigest() == "648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e"
rest = new[169794:]
pos = 0
def take(expected):
    global pos
    got = rest[pos]
    assert got == tuple(expected), (pos,got,expected)
    pos += 1

orientation_units = (var(18,16,0),var(18,17,0 if args.fixed else 2))
for lit in orientation_units: take((lit,))
for i in range(15):
    take([M(i,j) for j in range(40)])
    for u,v in itertools.combinations(range(40),2): take((-M(i,u),-M(i,v)))
for j in range(40):
    for i,k in itertools.combinations(range(15),2): take((-M(i,j),-M(k,j)))
for i in range(15):
    for j,v in enumerate(HOSTS): take((-M(i,j),var(18,v,ARM_COLOUR)))
for i,k in itertools.combinations(range(15),2):
    colour = PALETTE[tc(i,k)]
    for u,v in itertools.combinations(HOSTS,2):
        ju,jv = HOSTS.index(u),HOSTS.index(v)
        take((-M(i,ju),-M(k,jv),var(u,v,colour)))
        take((-M(i,jv),-M(k,ju),var(u,v,colour)))
assert pos == len(rest) == 180317
assert max(abs(x) for c in new for x in c) == 18629
assert all(abs(x) <= 18029 for c in new[:169794] for x in c)
# Catalogue variables first occur only after the original formula and two cubes.
aux = {abs(x) for c in rest[2:] for x in c if abs(x) > 18029}
assert aux == set(range(18030,18630))
assert not ({11598,12076,12554,13032} & aux)
print(json.dumps({
    "scheme": "fixed24" if args.fixed else "rotated36", "passive_colour": ARM_COLOUR,
    "formula": P.name, "sha256": hashlib.sha256(raw).hexdigest(),
    "bytes": len(raw), "header": [18629,350111], "parsed_clauses":len(new),
    "base_prefix_clauses_compared":169794,
    "base_prefix_sha256":hashlib.sha256(B.read_bytes()).hexdigest(),
    "orientation_units":list(orientation_units),
    "gadget_clauses_replayed":180317,
    "gadget_subcounts":{"orientation":2,"local_exactly_one":15+15*780,
                        "injectivity":4200,"arm_membership":600,"internal_colour":163800},
    "fresh_variables_exactly":[18030,18629], "fresh_variable_count":len(aux),
    "verdict":"FORMULA_STRUCTURE_VERIFIED_NO_SOLVER_RUN"
},indent=2,sort_keys=True))
