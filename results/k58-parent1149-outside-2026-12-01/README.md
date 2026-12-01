# Parent 1149: D-restricted outside incidence (NO CLOSURE)

The incumbent parent is exactly `row.cnf + case_pins(1149)`, SHA-256
`b521d40df62c80ed6437892b27ef763f8dd66ec4851dc408c27f387263a5ee17`.
Its 13 sender neighbourhoods are restricted to an explicit 28-point outside
universe. Six independently checked Lean declarations prove:

* each eligible pair has at least three distinct witnesses;
* every eligible rainbow triple has at least eight distinct witnesses;
* **if** thirteen finite sets have pairwise unions of size at least three,
  the sum of their cardinalities is at least 25 (not necessarily their union);
* the corresponding sender incidence bound is consequently at least 25.

One singleton and twelve disjoint pairs attain the abstract 25-incidence
bound. This is not a good colouring or physical realizability witness.

The exact pair and guarded-rainbow-triple formulas are retained in `out/`:

| input | variables | clauses | SHA-256 |
| --- | ---: | ---: | --- |
| `case1149-D2-outside3.cnf` | 25,881 | 185,922 | `1ea6cf986a5a46743b55f96054016ff1eb23233ae8a23d31f934548621d8cfac` |
| `case1149-D23-rainbow-full.cnf` | 81,651 | 314,908 | `687e7eb935cb89252a0c51ce08cdd5cd5b587f93f7b12caa322dac86d0b57758` |

The latter is the former plus 128,986 guarded rainbow clauses. Both preserve
the exact base-parent prefix. OR definitions and sequential counters are
semantic extensions: any eventual DRAT refutation of either would refute the
parent via the explicit model extension explained in
[MATHEMATICS.md](MATHEMATICS.md). They are **not** themselves claimed to be
DRAT derivable from that parent.

`outside-verify.json` records 3,964 pair and 25,075 triple semantic checks,
all normalized counter comparisons, and fresh-variable isolation. Complete
low-boundary testing is done through weight 3 for pairs and weight 4 for
active triples; higher-below-bound samples are correctly labelled randomized.

## Solver result: zero new exclusions

All five 600-second CaDiCaL runs—two overlap guards, overlap clique 13, outside
pair union, and the full pair+triple family—returned UNKNOWN. Their incomplete
traces were deleted rather than presented for positive DRAT admission. No SAT
or UNSAT verdict exists. `final-summary.json` and `logs/` preserve the receipts.

Second-sender accounting remains **65,790 / 28,738 / 8,061**; the distinct
frozen cover remains **101,594 CERTIFIED / 11,585 OPEN**. No perfect-balance
assumption, row/profile/Lemma-L/cover/Ramsey conclusion is used.

## Reproduce and audit

`verify.sh` rebuilds all formulas, repeats the semantic and finite checks,
compiles the exact `Parent1149D.lean`, checks the abstract sharpness witness,
timeout receipts and disposed traces, then compares the retained compressed
base/pair/triple formulas with the rebuilt bytes. It does **not** run a K58
SAT solver or replay a nonexistent certificate. In particular it rechecks that
1149 was not in the existing 65,790-case exclusion union.

`lean/K58/OutsideFamily.lean` is the integrated theorem module, with its six
axiom reports centralized in `Check.lean`. The standalone copy in this package
retains the same proof and local axiom prints.
