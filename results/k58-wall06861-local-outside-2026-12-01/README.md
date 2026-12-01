# K58 row 06861: D-based outside-union structure

## Result and status

This directory contains three newly Lean-checked structural corollaries and an
exact, independently encoding-audited strengthening of the unresolved wall-row
06861 `parent+C18` target: all pairwise bounds (P), the global rainbow bound
(G), and every guarded rainbow-triple bound (F).

* `triple_restricted_outside_four`: with a 15-point critical neighbourhood and
  pairwise non-critical incidence, two partner neighbourhoods restricted to a
  covering outside universe have union at least four.
* `lemmaD_three_outside_nine`: the outside-set form of $D_3$ at a 15-point base.
* `lemmaD_three_family_restricted_nine`: the exact enlarged-family/restricted-
  universe version used by the formula.

All three print only `[propext, Classical.choice, Quot.sound]`; see
`work/lean-build.log`. This is not an assertion of Theorem C, a parent closure,
or a change to either ledger.

For row 06861, these yield 105 pairwise bounds (P), one global sender bound
(G), and 455 guarded rainbow-triple bounds (F), proved in `MATHEMATICS.md`. The exact formula is
`work/06861-c18-dfull.cnf`:

| item | value |
|---|---|
| decompressed source `parent+C18` SHA-256 | `e6943dd2e35b562348c3c67dc96a8dcea2819534a21876471a06f9e3bd471305` |
| frozen parent SHA-256 | `90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae` |
| source clauses | 184,336 |
| pairwise D clauses | 25,830 |
| global D clauses | 747 |
| 455 guarded rainbow-triple blocks | 206,570 |
| total variables / clauses | 121,397 / 417,483 |
| target SHA-256 | `be4d419509323419c4612a47ca78bd9c24fd1cfcf466b6ac2c6894813dd70883` |
| target bytes | 8,709,332 |

The 184,336-clause source is retained unchanged as a prefix. Every added
variable is fresh. The semantic delta is exactly (P), (G), and the 455 instances of (F), with equivalent
fresh OR indicators and sequential counters; no capped-to-row implication is
used. A UNSAT proof would still need both complete DRAT replay and independent
review of the previously documented C18/orbit bridge before counting as a full
row exclusion. An UNKNOWN result would prove nothing about the row.

## Reproduce

Run from the repository root, using `bash results/k58-wall06861-local-outside-2026-12-01/verify_all.sh`:

```sh
bash verify_all.sh
```

That rebuilds the target, checks its source hashes and exact clause/API
semantics with `verify_dpair.py` and `verify_dfull.py`, recompiles `WallRowD.lean`, and prints its
axioms. The finite cardinality-network checks cover all
$\binom{27}{0}+\cdots+\binom{27}{4}$ low-boundary assignments for the pair
network, 21,906 boundary/random assignments for the global network, and all
27 colour patterns plus 21,385 boundary checks for the complete guarded
rainbow family. They are encoding checks, not a verdict on the parent.

## Current proof/search scope

One exact 600-second CaDiCaL 2.1.2 run returned `c UNKNOWN` (2,850,177
conflicts); one final Kissat 4.0.4 run on the identical new target returned
`s UNKNOWN` (3,617,939 conflicts). Both incomplete traces were fingerprinted
and deleted without DRAT replay. They are inconclusive and supply no
runtime-improvement claim. See `PILOT.md`. No new exclusion is claimed; the frozen cover remains 101,594 CERTIFIED / 11,585 OPEN; the second-sender split
remains 65,790 exclusions / 28,738 effective cases / 8,061 open hard parents.
