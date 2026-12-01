Status: **MEASURED on closing counterparts for SBVA, independent-set selectors, the
116-cell Hall cut and compact degree caps.** Static matched lex is settled in A3.
Direct-reified PB/RoundingSat and full/pinned maximal-colour performance remain open.
No Ramsey bound or ledger row changes.

# Revisit B: no-speedup verdicts after replacing timeout comparisons

The protocol is the one established in A3: same instance/pin/seed where possible, solver
counters as primary measurements, and a strict independent `drat-trim` replay for every
UNSAT used. An UNKNOWN result is discarded rather than treated as inertness evidence.

## 1. SBVA is structurally neutral on the closing control

SBVA 2 was rerun on the closing 0684ba38 physical formula. Its output has the same 6,612
variables and exactly the same 135,498-clause multiset as input, apart from metadata/order.
Therefore the previous “SBVA finds no reduction” conclusion is semantic and does not
require a solve-time A/B. This is one closing formula, not an exhaustive theorem that SBVA
can never transform a different parent.

## 2. The same closing 42-slot cube, three ways

The original source witness was reconstructed with the **inverse** of the stated Lean-to-file
permutation, ensuring every B word had five zeros and independent ordinary parts. Base was
`p cnf 45381 179528`, sha256 `fb0f619e…f11d`.

| variant | clauses | verdict | conflicts | decisions | propagations | proof bytes |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| base, 14 B words pinned | 179,528 | UNSAT, `s VERIFIED` | 620,924 | 2,078,545 | 43,469,811 | 52,108,495 |
| + 116-cell Hall cut | 400,440 | UNSAT, `s VERIFIED` | 648,934 | 2,293,500 | 41,175,917 | 54,100,247 |
| independent-set selectors | 340,304 | UNSAT, `s VERIFIED` | 1,012,054 | 3,112,309 | 68,389,788 | 88,472,861 |

Base has **7,271 core clauses and 2,009 RAT lemmas**, matching the historical certificate
exactly and independently validating the reconstructed pin.

Interpretation:

* The sound Hall-form cut adds 220,912 clauses. It costs **1.045× conflicts** and
  **1.103× decisions**, but saves propagations at **0.948×**. It would be imprecise to say
  either “2% slower proves inertness” or “it speeds up propagation”: the mixed completed-run
  effect is not a practical gain on this cube.
* The selectors have no models beyond the cell-level object (they are definitional). They
  cost **1.630× conflicts**, **1.496× decisions**, **1.573× propagations** and a **1.697×
  larger proof**. This settles their measured behaviour on this closed counterpart.
* The selector first hit a 1,000,000-conflict cap with no verdict. That run was discarded;
  raising the cap completed it at 1,012,054 conflicts and replayed the 88 MB proof.
  In particular, the closed-result evidence does not rest on that earlier timeout.

## 3. Compact degree cap: mixed instances, aggregate overhead

Eight UUU closing formulas, each with a completely reproduced bare proof/counter baseline,
were augmented with the universal `R(3,3,3)=17` cap using a `kmtotalizer` encoding rather
than the very large sequential counter used in older experiments. Standard-library controls
showed cardinality 15/16 SAT and 17 UNSAT as intended. All eight capped runs independently
returned UNSAT and replayed to `s VERIFIED`.

Each cap adds 136,880 clauses and 48,488 auxiliary variables.

| geometric mean cap/bare | ratio |
| --- | ---: |
| conflicts | 1.139 |
| decisions | 1.581 |
| propagations | 1.625 |
| DRAT bytes | 1.389 |
| wall time | 1.162 |

The spread matters: row `d0c32fbe` **improves** to 0.588× conflicts, 0.827× decisions and
0.539× raw proof bytes. Propagations nevertheless rise on every row. Thus the old blanket
“implied caps do not help” conclusion is too broad as an instance-level truth, but the
compact cap still gives no aggregate pipeline win here.

## 4. Static symmetry is answered separately in A3

On 16 closing rows x 2 seeds, matched static lex gives 0.984 conflicts, 1.017 decisions,
1.032 propagations and 1.013 DRAT core: no material improvement. All 64 runs had exact
counters and raw DRAT hashes reproduced and replayed. Restricted dynamic orbital branching
was sound but slower on two closing rows. A3 also proved that auxiliary clauses destroy the
shape-555 placement symmetry.

## 5. What remains genuinely undecided

* **Direct-reified native PB.** The old OPB attempt made per-edge equalities native but
  translated ticket/counter CNF clauses individually and returned UNKNOWN. Reified native
  cardinality constraints, with VeriPB/CakePB rather than DRAT checking, remain untested.
  Old two-orders-of-magnitude throughput deficit is a prior observation, not a PB
  impossibility theorem.
* **Full/pinned maximal-colour normal form.** Both old arms merely reached 1M conflicts.
  The accepted configurable-normal-form Lean result is existential equisatisfiability, not
  full/pinned MCF or an exact-row byte-to-model bridge or a performance result. No positive
  or negative performance verdict is added here.
* More generally, the mixed Hall and cap effects show why a blanket “implied clauses hurt”
  statement is too strong. On these test beds the bare encodings nevertheless win in
  aggregate, so no candidate receives a deployment recommendation.

## 6. Files

`notes.md` carries exact per-step checks. `work/bench42.py` and `work/42/` contain the three
42-slot runs; `work/degreecaps.py` and `work/degreecaps/` the eight cap runs and cardinality
controls. SBVA's direct comparison is `checks/sbva0684.log`. Large proofs were deleted after
successful strict replay; their hashes, core statistics and solver output remain.
