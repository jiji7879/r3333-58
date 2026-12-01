# Case 1500: independently certified positive placement branch

**Result:** the exact 50-literal positive placement branch of second-sender
hard case 1500 is UNSAT. **This does not close case 1500 and adds zero hard-parent
or frozen-cover exclusions.**

The positive strengthened input is `out/case1500-pos-D2-union-ge3.cnf` after
decompression, with 19,254 variables, 172,256 clauses and SHA-256
`4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441`.
It contains the exact row+47-unit parent, 50 positive placement units, and the
full outside-union condition
$|(Z_{18}\setminus Z_{17})\cup(Z_{19}\setminus Z_{17})|\ge3$.

Counter orientation matters: an at-most-36 counter is applied to the **39
negated** auxiliary OR variables, so it enforces at least three true union
witnesses. The independently rechecked extension semantics let every parent
model extend into this strengthened formula. No capped-to-row implication,
lex leader, unsupported root transfer, or arbitrary placement blocking is used.
The placement itself is a fully specified list of 50 positive literals; its
complement is one exact 50-literal negated clause.

## Independent DRAT result

The retained raw proof has 845,474,009 bytes and SHA-256
`445500bdbc903ee19f42549655576561486ebd9b3c0c049fb070adea219b61b6`.
Its 518,834,202-byte gzip has SHA-256
`5562cabde23f14706ee79469f8a7c17dec27815d931b43024ddbc1f5b131999d`.

The coordinator independently rebuilt all formulas and DRAT-replayed the
positive branch in a separate directory:

```text
read 845474009 bytes from proof file
c 7302 of 172256 clauses in core
c 3245821 of 10022721 lemmas in core using 157127015 resolution steps
c 0 RAT lemmas in core
s VERIFIED
c verification time: 275.355 seconds
checker_returncode=0
```

The complete receipt is `logs/independent-positive-drat-trim.log`. The member's
separate replay earlier reported `s VERIFIED`, zero RAT, in 451.750 seconds;
these are two replays with different resource contention, not a solver-speedup
claim. `D2Outside.lean` independently reproduces the already integrated
`K58.triple_outside_three` statement and uses only the permitted axioms.

## Exact residual: full case still OPEN

The complementary input `out/case1500-neg-D2-union-ge3.cnf` has SHA-256
`222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9`.
Because the positive branch is UNSAT, every parent model must satisfy the
50-literal negated-placement clause. The identical D extension applies to
every surviving model. Conversely, this residual contains the original parent.
Therefore **the original parent and this negative-plus-D residual are
equisatisfiable**. An independently replayed UNSAT on that residual would
close case 1500 exactly once. Following earlier cap refusals, I subsequently
completed an exact residual solver attempt: **Kissat 4.0.4 returned `s UNKNOWN`
after a full 600-second wall limit**, with no retained proof. Its exact receipt
is `logs/case1500-neg-D2-union-ge3.run.receipt`. It is not a verdict of SAT or
UNSAT and does not close the parent. The unrestricted D parent pilot was also
UNKNOWN at 600 seconds.

This case contributes zero hard-parent exclusions. After the separate six-parent
certificate update accepted below, the second-sender state is **65,796 / 28,732 /
8,055**, not an increment from case 1500. The distinct
frozen cover remains **101,594 / 11,585**. Case 1500 is not in the existing
65,790-case exclusion union.

## Artifacts and reproduction

`out/*.cnf.gz` retains the compressed base, positive and residual formulas.
The large compressed proof is deliberately **not committed to Git**;
`proofs/external-paths.json` identifies its immutable project location and exact
identities. `manifest.json`, `branches-manifest.json` and
`independent-check.json` retain the structural and small exhaustive checks.

From the repository root:

```sh
# Fast: independently regenerate formulas and semantics, compile the Lean
# statement, check the compressed inputs and proof identity, and revalidate logs.
bash results/k58-case1500-positive-branch-2026-12-01/verify.sh

# Full: also decompress the retained certificate and replay drat-trim again.
bash results/k58-case1500-positive-branch-2026-12-01/verify.sh --replay
```

The production ledgers are untouched. `REPORT.md` and `SEMANTICS.md` retain
the original mathematical and solver-stage reports.
