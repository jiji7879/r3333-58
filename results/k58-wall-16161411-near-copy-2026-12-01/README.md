# Row 06861a3df60c: near-copy reduction, exact guards, and scoped refutations

**The row remains OPEN.** The global frozen-cover ledger remains 101,594 certified / 11,585 OPEN.
This package allows follow-up work on the useful reduction without mistaking it for a row closure.

## The useful mathematical restriction

Let $M=N_1(17)$. In this family it is the marked 15-point T-template

$$M=\{0,1,3,7,12,33,34,35,36,37,47,48,49,50,51\}.$$

It has size **15.** So requiring every critical neighbour to overlap $M$ in at least 15 points
collapses to full containment $M\subseteq N_1(x)$, not the earlier 16-subset family of row
`00457a253b04`. The at-most-14 clause at a vertex $x$ is just the single negated containment clause.

A direct specialization of the accepted class bound gives the two-containment contradiction. If
$M\subseteq N_1(x_1)$ and $M\subseteq N_1(x_2)$, different partner colour classes at $x_0$ total at
most $12+12+16=40<42$, forcing a common colour $d$. At a partner the other two relevant bounds give
$11+12+16=39<41$. Since `block1={17..32}` has no internal colour-1 edge, the non-colour-1 edge
hypotheses needed at $x_0,x_1,x_2$ are automatic. **No two such exact $M$-copies exist at $K_{58}$.**

Hence if $P$ is the frozen parent and $C_x$ is the negation of full containment at $x$, then:

- `P + C_x` UNSAT forces full containment at $x$;
- the actual order-10 stabilizer supplies another full containment at a different vertex;
- the two containments contradict the lemma.

The replayed stabilizer fixes $M$, classes 0/2/3 and the fixed colouring, maps the block-1 guards and
preserves block-0 guards and bounds. The orbit containing 18 is `{18,25,27,29,32}`. Clause ordering of
counter encodings need not be literal-invariant; the argument uses their semantic constraint families,
as documented in `STRUCTURE.md`.

## What is independently certified

### Dual containment at vertices 18 and 25

`certificates/parent_contain18_25.cnf` is precisely the parent plus the 30 units expressing
$M\subseteq N_1(18)$ and $M\subseteq N_1(25)$, with source hash

```
d7248165324f6f4ef4299d6b16102c0e8bcf0ca3b0f14653cb727c5caa06c595
```

The judge independently replayed `certificates/contain18_25.drat`:

```
c 2406 of 184365 clauses in core
c 2117 of 16779 lemmas in core using 18214 resolution steps
c 0 RAT lemmas in core
s VERIFIED
```

This is the scoped contradiction underlying the single-clause route. It is not an exclusion of the row.

### Exact three-copy subcase on $M$

`certificates/PF-subcase-B3.cnf` also forces $M\subseteq N_1(18)$, $M\subseteq N_1(19)$ and
$M\subseteq N_1(20)$, through exact equivalences on fresh indicator variables. Its final units are
19628/19629/19630. Independently, `drat-trim` gave `s VERIFIED`, 10 core clauses, 1 lemma, 0 RAT
lemmas. This is another scoped counterexample, not a global or row-wide result.

## What did not close

- **Bare parent:** the native CaDiCaL run on the exact first-tier parent was UNKNOWN at 600 seconds.
- **Strengthened near-copy family:** its 600 s CaDiCaL run was also UNKNOWN. The large 15-point
  equivalence definition and at-most-two clause block is new data, not propagation-implied by the
  guard layer, and not a DRAT proof of the bare parent.
- **Single $C_{18}$ target:** the first 600 s attempt timed out. A second exact-input run, recorded
  in `C18_1200S.md`, again returned `c UNKNOWN` at exactly 1,200 s. Its 1,407,388,241-byte
  incomplete trace was discarded without attempting positive DRAT admission.

No bare-parent refutation, SAT witness, production ledger change or Ramsey-bound conclusion follows
from those timeouts. Full instructions and all three independent scoped reports are provided here,
not merely solver outcomes.

## Reproduce

```sh
python3 results/k58-wall-16161411-near-copy-2026-12-01/verify_subcases.py
```

That independently rebuilds the containment-unit interpretation and replays the two small retained
proofs. `STRUCTURE.md` has the specialized theorem and orbit argument; `BARE_PARENT.md` has the exact
600 s bare-parent accounting; `NEAR_COPY_ENCODING.md` has the strengthened near-copy encoding,
indicator construction and open family run. `summary.json` records exact source hashes and scope.
