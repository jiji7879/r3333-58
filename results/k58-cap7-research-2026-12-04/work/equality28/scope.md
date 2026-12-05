# Scope notes after the equality-28 retraction

**The claims attributed to `lemma.md` below are withdrawn.** Its count should
use $|M|=17+s$, giving $a_0=g$, not $|M|-1=16+s$ and $a_0=g-1$. Hence it does
not exclude union 28 or prove $q(U,X)+q(V,X)\ge12$. The SAT calculations below
were auxiliary relaxations only and never closed the original case. In
particular, an unfinished equality-28 CNF can no longer be called an input that
"should be UNSAT" on the strength of this note. See `RETRACTION.md` for the
checked off-by-one correction and `check_counts.py` for the corrected algebra.

The remainder is retained as historical context, not as a valid proof summary.

## Historical scope of the red-only reduction (computation, for context)

Two SAT experiments bound what the lemma in `lemma.md` can and cannot reach.
All instances are mine (`eq42.py`, `eqmodel3.py`), built from the definitions,
solver CaDiCaL 1.5.3 via python-sat.

## 1. 42-vertex red-only relaxation of a common site: SAT

`eq42.py`: vertices U,V, seven marks a,b,c,d,e,f,g, exterior P (33, containing X),
with

* U,V red to the seven marks and to nothing in P;
* marks pairwise non-red, each mark of red degree exactly 15 inside the 42;
* |A_a| = |A_b| = |A_c| = |A_d| = 13, |A_i n A_j| = 5 on the five seven-pairs and
  = 2 on the free pair cd, triple intersections exactly {X}, no site of P\Q in
  three charts, Q (5 sites) red to X only;
* red codegree <= 7 everywhere, red triangle free.

Result: **SAT** (1.0 s, 161k vars, 653k clauses). So the common-site picture is
*not* refuted by red-only facts local to these 42 vertices. The 42-vertex
formulas of the project that do refute the 147 equality layouts also carry the
full four-colouring, the mixed codegree bound 5 and the U15/T15 template
embedding of the seven marks. Therefore a proof that no common site exists at
all needs either the 58-vertex private arms plus alpha <= 16, or the colour /
template structure - not q-counting alone.

## 2. 58-vertex red-only equality structure: open

`eqmodel3.py`: the full class decomposition of the common-site picture at
h = 4 (U,V,X; S = the four marks; A,B,C the 3-sets red to exactly two centres;
Pu,Pv,Px the 5-sets red to exactly one; M the 27 vertices red to none), with the
group structure of M pinned by the rigidity of `lemma.md` section 3, red degree
15, red codegree <= 7, red triangle free. CaDiCaL did not decide it within
15 minutes (2.6M clauses; the codegree cap is the hard part). An earlier version
without the pinned groups was also undecided in 25 minutes. Note this instance
encodes the *union=28* case which `lemma.md` refutes by hand, so it should be
UNSAT; the run is not used as evidence for anything above.

## 3. What the lemma settles

* the union-28 case of C7b: impossible, hand proof, all anchor types;
* hence any common-site layout has |A_1 u A_2 u A_3 u A_4| <= 27 and needs
  q(U,X) + q(V,X) >= 12. The screened census in `docs/equality_README.md` reports
  no layout with union <= 27 at all, so for those 160 anchor pairs the
  common-site case is now closed without the 147 42-vertex proofs.
* the residual (union 22..27) case stays open; the count is feasible there
  (section 2 of `lemma.md`).
