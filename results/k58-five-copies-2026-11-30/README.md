# Five-copies residual configuration: accepted structural results (30 November 2026)

This package records the two accepted results of swarm `smx3j4zyc` and Q3 of the high-overlap
discussion. It adds **no exclusion** to the K58 row ledger.
The independently certified state remains **65,787 exclusions, 28,741 effective cases and 8,064 open
hard parents**, from the separate direct proof for case 1634.

## Q1–Q2: five copies are realisable through $K_{41}$

`verify_models.py` independently checks all ten supplied colourings. Each is a complete graph with
$n(n-1)/2$ coloured edges, four available colours and no monochromatic triangle. For each,
vertices 16–20 have **exactly** the common colour-1 neighbourhood $Z=\{0,\ldots,15\}$:

$$n\in\{21,24,27,30,33,36,39,39\mathrm{p},40,41\}.$$

The $K_{40}$ example has a sixth such vertex (27); the $K_{41}$ example has exactly the five pinned
copies. Thus there is no size-independent local contradiction at up to 41 vertices. The solver runs
at $n=42,43,45,48$ were timeouts only. **Existence at $n\geq42$, existence at $K_{58}$, and the row's
satisfiability remain open.**

The corrected structural lemmas in `MATH.md` give, for any good 4-colouring:

- every colour degree is at most 16;
- a colour-independent set has size at most 5;
- a vertex outside a $(3,3,3)$-free 16-set cannot avoid colour 1 on all 16 edges into it;
- at most 16 vertices can share one identical colour-1 neighbourhood;
- each pinned copy has colour-1 degree exactly 16, its other three degrees sum to 41 and lie in
  $[9,16]$, and same-colour neighbourhoods along a copy-copy edge are disjoint.

The off-colour-1 argument needs only $R(3,3)=6$, not template uniqueness. The complete $K_{16}$
catalogue has **72 colourings in exactly two $S_{16}\times S_3$ classes**, not one. Every colour
class is Clebsch `srg(16,5,0,2)` with independence number 5. Any exhaustive future `pinZ` search must
run both templates or prove an orbit reduction; constructing a model under one template is valid
positive evidence.

The W-to-Q independence rule was recomputed independently over all $3^{10}$ assignments: 17,136 are
triangle-free, with 16 independence tuples and $\alpha_0+\alpha_1+\alpha_2\ge8$, attained by
$(2,3,3)$ and permutations. In particular $\alpha(C_5)=2$, not 3, while the intended local slack
still holds. `work/k5alpha.py` reproduces this census and `work/classes16.py` replays the complete
72-colouring/two-class computation (about four seconds here).

## Q3: no exclusion is supplied by the existing root/marked-vertex choices

The accepted narrow answer is **no**. The frozen encoder has index fields, not neighbourhood extrema.
Its choices are pinned-template orbit representatives, placement orbits and the ticket pigeonhole.
For this row the kind-`-` cell has one canonical marked position, not an extremal neighbourhood
selection. Moreover, with arm size 14 and threshold $t=5$, an admissible marked-position set has

$$|M|\ge 14-5+1=10,$$

so at most four arm positions lie outside $M$. It cannot exclude all five sender copies. Relabelling
also preserves common-neighbourhood multiplicity, and the ticket-balanced root constrains sender
counts rather than neighbourhoods.

A root-based exclusion would additionally need a copy with three critical colour degrees **and** that
same copy ticket-balanced, followed by a completed profile. Neither prerequisite is available. The
literal formula is not clause-invariant under the natural twin map (68 clauses of `row.cnf`, 2,171 of
`five_copies.cnf`), so no antisymmetric-entailment shortcut is accepted. A multiplicity/profile theorem
or a checked direct refutation is still required. The 10-pivot + 291-support capped-to-row debt is
unchanged.

One unsupported guard-redundancy sentence in the member's Q3 prose is **excluded** from this package:
its own data allowed both guard polarities. No guard implication or projection-invariance claim is used
here.

## Files and checks

- `MATH.md`, `EVIDENCE.md`: corrected member theory/evidence; the only ledger-number update is the
  current 65,787/28,741/8,064 state in the scope paragraph.
- `work/model_*.json`: ten explicit models, all independently replayed.
- `work/classes16.py`, `work/classes16.json`: all splits and the exact two-class quotient.
- `work/k5alpha.py`, `work/k5alpha.json`: exhaustive $K_5$ independence census.
- `verify_models.py`, `verify.log`: independent model and $K_5$ checks.
- `member-SHA256SUMS.txt`: member manifest; `SHA256SUMS`: this package's manifest.

Run:

```sh
python3 results/k58-five-copies-2026-11-30/verify_models.py
(cd results/k58-five-copies-2026-11-30/work && python3 classes16.py)
(cd results/k58-five-copies-2026-11-30/work && python3 k5alpha.py)
```

No UNSAT, row/profile/cover/Lemma-L/Ramsey-bound or timeout-based claim is made.
