# Root-shared K58 witness: exact semantics and artifact record

## Scope

This is an auxiliary-encoding replacement for `pb58w.F.witness`, instantiated at
centres 2..7 in the supplied `pb58c` case. It does **not** alter a physical edge,
root/case pin, degree cap, support bound, or the red-link classification. It is
not a proof that a case is UNSAT, and no solver was run by this member.

The production comparison is root kind U, centre case `(U, palette 0, root 0)`,
`nwit=6`. The root-0 file here is an exact reference for independent regeneration.
A fresh pilot should instead use a separately hashed representative from the
accepted 24-case list, only after independent semantic acceptance.

## 1. Original witness semantics

For centre `a`, the candidates are `0` and the 42 vertices in the three outer
14-vertex root-colour cells. The root case unit fixes `E(a,0)=red`. The original
972 auxiliary variables are:

* 12 selectors `(k,pi)`, for `k in {U,T}` and six non-red palettes `pi`;
* 315 chart-colour variables `tc[i,j,c]`, indexed by the 105 unordered template
  edges and `c in {0,1,2}`;
* 645 role variables `y[v,i]`, for all 43 candidates and 15 template positions.

The red implication in both directions and the two injectivity/coverage
families give precisely 15 active candidates, including 0, and a bijection
`P[i]` from template positions to these candidates. The 568,890 gluing clauses
say

`E(P[i],P[j]) = 1 + pi(T_k[i,j])` for every real template edge `i<j`.

Dummy diagonal matrix entries are never used; in particular they are not
palette-permuted in any normalization below.

## 2. Local chart normalization (not a global symmetry quotient)

For each `(k,pi)`, the code independently backtracks over distinct-vertex edge
relations and finds a vertex bijection `q` satisfying

`T_k[q[i],q[j]] = pi(T_k[i,j])` for all `i<j`.

If `r` is the old position of physical host 0, choose a colour-preserving
automorphism `h` of `T_k` sending `q[r]` to its root-position orbit
representative. There are three U representatives and nine T representatives.
Define

`newpos = h ∘ q`, `R = newpos[r]`.

Then `R` is one of the 12 normalized representatives and

`T_k[newpos[i],newpos[j]] = pi(T_k[i,j])`.

Reassign the **same physical host** `P[i]` to role `newpos[i]`. Neither the
physical support nor any physical edge colour changes. The chart after this
auxiliary relabelling has identity palette and physical host 0 at `R`.
`normalizer()` checks this equation on every edge, and the controls cover all
180 combinations `(k,pi,r)` and reach every one of the 12 normalized states.
This is existential auxiliary re-extension, not physical recolouring, not a
global host permutation, and not a disjoint partition of the old auxiliary
assignments.

## 3. New variables and structural clauses

Each witness has 643 fresh variables:

* 12 one-hot selectors `s[k,R]`, one per normalized state;
* one flag `kindU`, fixed by implications from the selected state;
* 630 shared role variables `y[v,i]`, only for the 42 outer candidates.

Physical host 0 needs no role variable: `s[k,R]` is its occupancy certificate at
`R`. The non-negated-red implication `red(a,v) -> some y[v,i]`, role-to-red
implications, host at-most-one-role, position coverage, and position
at-most-one-candidate are retained for the outside vertices.

A root selector occurs positively in the coverage clause for its position.
For every selected `(k,R)` and outside `v`, `[-s[k,R],-y[v,R]]` prevents an
outside candidate from sharing the physical root's role. Consequently every
non-root position is occupied by an outside candidate and exactly 14 outside
candidates are red-active. Together with the pinned root `0`, this reconstructs
the required 15-point support in both directions.

### Root support

Let `q_v = E(0,v) in {1,2,3}` be the already pinned root-cell colour. For each
normalized state and active outside candidate, emit

`[-s[k,R], -red(a,v)] + { y[v,j] : j != R, T_k[R,j]+1 = q_v }`.

Thus, if the selected root role is `R` and `v` is in the red link, its unique
role has the correct template colour towards the physical root. This clause is
valid in every original model. Conversely, it enforces all original root-star
edge requirements when combined with the root spokes and exactly-one-role
rules.

## 4. Union gluing: why no required incidence clause is lost

For an unordered pair of template positions `(i,j)`, each normalized state
permits only the ordered pair of physical root cells

`(T_k[R,i]+1, T_k[R,j]+1)`.

For each such permitted ordered cell pair, retain the candidate-pair clauses
for the distinct required template-edge colours over the 12 states. If U and T
require the same colour for that cell pair, only one clause is emitted. If they
require different colours, the existing `kindU` flag guards the two versions.
All other candidate-pair/position combinations are omitted. This gives exactly
141,834 gluing clauses; 134,442 are ternary and 7,392 have the kind guard.

The union is complete, not a heuristic filter. In any satisfying new valuation,
an assigned `y[v,i]` implies that `v` is active. Root support then forces its
unique role into the cell prescribed by the selected state. The same argument
applies to the other endpoint. Hence every true pair of roles appears in the
union for the selected state, and the required physical edge-colour clause is
present. If a retained clause was introduced by some other state, either its
kind guard is inactive or the selected state's root-support domain and chart
colour identify exactly the same required clause. No active incidence
constraint is dropped.

This argument is also why it would be incorrect merely to intersect or count
root-cell domains. The encoder retains the full pairwise physical incidence
constraints on every permitted domain.

## 5. Two satisfying-valuation reconstruction directions

### Original to new

Decode the original selected `(k,pi)` and placement `P`. Apply Section 2. Set
only `s[k,R]`, set `kindU` according to `k`, and transfer each outside role
`y[P[i],i]` to `y[P[i],newpos[i]]`. Leave every other new auxiliary false.
The structural clauses follow from the old ones and bijectivity of `newpos`.
Root support and occupancy follow from `T_k[newpos[i],newpos[j]] =
pi(T_k[i,j])` and the unchanged physical edges. Every union-gluing clause
holds by the same chart equation.

### New to original

Decode the unique `(k,R)`. Use identity palette, put physical host 0 at `R`,
and decode all outside roles. Root support, coverage and injectivity produce a
15-point colour-preserving `T_k` chart with the physical root fixed correctly.
By Section 4 every internal physical edge has its required identity-palette
colour. Set the original selector to `(k,0)`, its `tc` variables to `T_k`, and
its role variables (including host 0 at `R`) from this placement. This is an
explicit satisfying valuation of all 972-variable/589,295-clause original
witness clauses, including clauses omitted from the new representation.

Therefore the original and new witness formulas have the same **physical
projection**. They need not have the same number of auxiliary valuations.
This is the required equivalence for using UNSAT of the new exact formula as a
refutation of the corresponding attached physical case (with an independently
replayed certificate); it is not itself any such refutation.

## 6. Exact counts and reference identity

Each witness, independently cross-checked by m7's family audit:

| family | clauses |
| --- | ---: |
| selector one-hot + `kindU` implications | 79 |
| outside red/role structure | 5,082 |
| 15 position coverage clauses | 15 |
| position pairwise injectivity | 12,915 |
| root occupancy exclusions | 504 |
| root support | 504 |
| union gluing | 141,834 |
| **total** | **160,933** |

The clause-width census is `2:18537, 3:134442, 4:7392, 6:168, 7:336,
12:1, 16:42, 42:6, 43:6, 44:3`.

The exact six-witness comparison is:

| version | variables | clauses |
| --- | ---: | ---: |
| attached U/U0/root0 | 164,277 | 3,981,416 |
| root-shared reference | 162,303 | 1,411,244 |
| change | -1,974 | -2,570,172 (-64.5542%) |

The no-witness base remains 158,445 variables / 445,646 clauses and was compared
ordered-clause-for-ordered-clause with `pb58c.build('U',(U,0,0),0)`. The six new
blocks occupy disjoint auxiliary intervals 158446..162303. Canonical DIMACS:

* file `U-U0-root0.shared.cnf`, 30,354,899 bytes;
* SHA-256 `f8242345018ddc1786c90a1da13514055c6637d49593221be0288540631114db`;
* generator `root_shared.py`, SHA-256
  `87e9a6d0400009780654388ded4f92d8c4928331769f1e56aea1022580579898`.

Generation took 0.753 s inside Python (1.40 s process/wall measurement) and
about 542 MB maximum RSS. This is a size/build measurement, not a SAT-runtime
measurement. Clause reduction alone is no evidence of UNSAT, satisfiability, or
a completed performance improvement.

## 7. Controls and boundaries

`root_shared_controls.py` constructs total satisfying valuations and checks
clauses directly, without invoking a SAT solver:

* all 180 original `(kind,palette,root-position)` sources satisfy their complete
  original witness and their normalized shared-role valuation satisfies every
  new clause;
* all 12 normalized targets satisfy both new and reverse-reconstructed old
  formulas;
* deliberately changing edge `(16,17)` from non-red colour 3 to colour 1 gives
  zero embeddings under an independent exhaustive 180-choice semantic
  backtracker;
* swapping active hosts in different root cells is rejected by both encodings;
  occupying a normalized root role with an outside host is rejected.

The author-side control run took 43.74 s and about 194 MB maximum RSS. These
were not treated as independent acceptance. Subsequently m6's separately
implemented `shared_acceptance.py` passed all 180 forward and 12 reverse
valuations plus the negative semantic checks in 11.332 process-CPU seconds
(receipt `m6/receipts/shared-acceptance.json`).

A separate m7 generator reproduced both the root-0 reference hash and the fresh
root-1 target byte-for-byte. The approved pilot target is therefore fresh
U/U/palette-0/root-1, `m7/candidate-shared-U-U0-root1.cnf`, 162,303 variables /
1,411,244 clauses / 30,354,899 bytes, SHA-256
`fcb7331377ca32ae05c6c74818c3f75c12f9577655003476ac84d4eb443df373`.
M2 explicitly approved one guarded run of at most 600 seconds on exactly that
hash, without m4 add-on counters. The completed result was **OPEN**, not SAT and
not a refutation. Exact m7 receipt data:

* 600.421507 wall seconds, 599.466834 solver-process CPU seconds;
* 6,100,881 conflicts, 30,135,040 decisions, 4,026,829,645 propagations and
  206,764 restarts (about 6.72 million propagations/second);
* maximum observed process RSS 384,561,152 bytes, no resource-cap abort, and
  unchanged candidate SHA after solving;
* maximum sampled partial proof 1,597,771,776 bytes; all 1,597,839,810 bytes of
  unverified capture were deleted, with no retained raw DRAT and no replay or
  `s VERIFIED` claim.

The checked 64.5542% clause reduction is therefore independently established,
but **no comparative solver speedup or case closure is established**. The pilot
uses a new artifact and a fresh representative, not another timeout on the
supplied formula. The still-open `(15,14,14,14)` wall, 352 live frozen rows, and
the actual `R(3,3,3,3)` status are unchanged by this encoding work.
