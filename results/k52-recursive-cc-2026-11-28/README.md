# First bounded recursive cube-and-conquer on K52

## Bottom line

**There is early, measured promise in structured splitting, but no full
one-of-six case closure and no new Ramsey result.** Four colours of one free
edge independently gave useful refutations. A naive depth-first binary policy
also generated certificates, but spent its node cap down one nested spine.
Input-order occurrence ranking and a uniform shallow split were much less
useful. These are bounded local measurements, not a proof-time prediction.

The six supplied cases are stated by the package to be jointly exhaustive for a
good four-edge-colouring of K52 with no monochromatic triangle. The argument uses
$R(5,5)\le46$ ([Angeltveit–McKay, arXiv:2409.15709](https://arxiv.org/abs/2409.15709)),
not an automorphism hypothesis on a whole colouring. I checked the paper's stated
result, not its underlying machine proof. Closing one of these cases would
eliminate only that template case; closure of all six would prove $R_4(3)\le52$.
A checked SAT model in any one would establish $R_4(3)\ge53$. Neither was found.

Archive SHA-256: `1499967aa8d146c0827859f11d137a132c45e5532bd3cded71b3a9170176e162`.
All 438 non-manifest hashes matched. Every supplied K51/K52 CNF was also
reproduced byte-for-byte by an independently written encoder, and all six K50
controls passed the fixed-template, suffix-sorting and full-clause checks.
The external runner sets `row=None`, uses no K58 marked roots, degree profiles,
physical-variable limit, or initial `[-1413,1014]` assumption, and has an empty
initial cube. The supplied anchors and lexicographic suffix sorting are part of
the input case formula.

## Generic binary pilot: `52_star_0`

Input CNF body SHA-256: `1a660925135154c8557a0aa7526d5138b2aaf8d3e9939293d5e6e9d0c13601fe`.
It has 5,688 variables and 98,378 clauses, including 30 fixed edges and the
fixed-width ordering prefix variables.

Budget: 60 s and 100,000 conflicts per fresh leaf, 240 s total recorded attempts,
at most 32 nodes, default CaDiCaL policy and isolated composition; outer tool
cap 600 s. It stopped at the **32-node cap after about 58.14 s**, with 56.162 s
of attempt/split accounting left out of the 240 s budget. Most OPEN attempts
hit their conflict cap within seconds, not the full 60-second wall cap.

- **14 checked UNSAT leaves**, deepest nested cube 17, total 7,669,625 bytes of
  DRAT proofs;
- **18 SPLIT nodes**, no completed internal subtree and no parent DRAT;
- **five pending leaves**, all without receipts at the cap.

The exact frontier is in `pilot.json`. It includes both children beneath the
last depth-17 node and very shallow branches `r10=[65,-89]` and `r0=[-65]`.
The last, negative polarity of the first split was never explored. The positive
spine's individual UNSAT leaves are not a percentage of the wall case, and did
not finish a parent. A subsequent `nested_external.py verify` replayed the saved
closed leaves and correctly returned root `OPEN`.

This is a useful mechanism test but a warning about policy: **simply increasing
that depth-first budget risks repeating the same long-spine behaviour.**

## Whole-edge four-way split (independent member run)

This splits on the four colour literals of edge `(0,50)`, variables 181–184.
The native leaf statuses shown below were independently rebuilt and replayed by
the coordinator.

| Full ordered cube | Native result | Proof information |
|---|---|---|
| `[181]` | UNSAT | 978,780-byte DRAT |
| `[182]` | UNSAT | 11,317,385-byte DRAT |
| `[183,173]` | UNSAT | 573,272-byte DRAT |
| `[183,176]` | UNSAT | 50-byte unit-propagation refutation, 1 conflict |

The four closed calls took **2.095568373 s combined native solving**. A 20 s
root attempt was UNKNOWN. The open branch `[183]` (edge `(0,50)`, colour 2) was
split once more on edge `(0,48)`, variables 173–176, with two further closures.
Three exact terminal leaves remain OPEN:

```text
[183,174]   [183,175]   [184]
```

Their parent `[183]` and the case remain OPEN. The independently regenerated
root colour ALO cover, inner four-colour cover, and complete seven-leaf
coverage all verified. The inner cover's stored new-hue exclusions and the
ordinary negated full child cubes are equivalent under parent literal 183 but
have different byte hashes; this was checked explicitly, not mistaken for a
stale proof. A synthetic complete four-way parent composition also verified.
No actual case parent composition was claimed.

## Adaptive binary comparison (independent member run)

The adaptive occurrence/unit-propagation policy chose splits 65, 69 and 89 at
two levels and closed one of four leaves. A raw occurrence-ranked static policy,
splits 45, 46 and 49, closed none under the same short per-leaf caps.
Extending only the adaptive tree left seven terminal cubes: **three UNSAT and
four OPEN**.

- `[-65,+69]` and `[+65,-89,+93]` are valid zero-byte unit-propagation
  refutations caused by the lexicographic sorting constraints;
- `[+65,+89,+113]` has a properly replayed 641,552-byte DRAT.

The remaining OPEN cubes are `[-65,-69,-61]`, `[-65,-69,+61]`,
`[+65,-89,-93]`, and `[+65,+89,-113]`. The three closes correspond to cube
weight $4/8$, only a discrete-tree count, not a work or difficulty fraction.
Measured native solving totalled 86.20 s within the 120 s member cap. The
report's caution is essential: the immediate gains are mostly sorting-branch
pruning, not refutation of the unrestricted combinatorial core. There is no
speed ratio inferred from cold-start leaf timings.

## Equal-cap comparison across all six cases

A separate run used the same $x_1$ split on edge `(0,5)` in all six cases: an
8-second root versus two 4-second children (equal 8-second total cap).
All **18 runs returned UNKNOWN**:

- root conflicts: **1,278,801**;
- sum of the two child conflict counts: **1,679,870**;
- observed ratio: **1.31362894**;
- UNSAT/SAT cases closed: **zero**.

Although that ratio is reproducible in the saved receipts, it is merely a
conflict-throughput observation under cold restart and changed search
trajectories. It does not measure distance to either a refutation or a witness.
The uniform shallow split alone is not a promising proof-closing policy at this
budget. Deliberately contradictory controls and their composed DRATs all passed,
but do not certify any unrestricted case.

## Proof machinery repaired

The K52 experiment introduced no weakening of the proof checker or of K58's
frozen defaults:

- `nested_cc.py` gained `new_external` for a canonical supplied DIMACS source,
  retaining all origin/query/path hashes, model checks, DRAT replay and OPEN
  semantics. `execute` gained an optional `max_nodes` receipt cap.
- `nested_external.py` is the separate generic CLI; source and test code are in
  `tools/color-resolved-wallcc/`. It retains overflow-safe default budgets and
  one-writer-per-run-directory discipline.
- `leafcert` now has an external subprocess deadline in addition to cooperative
  `--time`/`-t` flags. A deliberately noncompliant child returns UNKNOWN after
  the deadline, never SAT, UNSAT or exhaustive coverage.
- `campaign.check_trace` allows a missing byte-count diagnostic **only for a
  literally zero-byte proof**, after the real checker returns
  `s VERIFIED`. A consistent CNF with an empty proof is still rejected, and all
  nonempty stream-length and corrupted-proof guards stay active.

For compressed input, `origin.source_sha256` identifies the **uncompressed input
text** while `query_sha256` identifies the exact canonical CNF read by the
native solver and proof checker. They are not the gzip container hash.

Small controls pass: external SAT/model and UNSAT/DRAT, capped recursion,
duplicate-start protection, corrupt-proof rejection, exact child covers,
cumulative receipts, and the forced timeout. Existing native, nested, leafcert
and flat suites also pass (`leafcert_selftest.py` remained 22/22). In addition,
**8 independently truth-table-UNSAT toy formulas** produced 32 checked leaf
proofs, eight composed parent DRATs and eight successful resumed parent
replays. Those are tiny controls only, not K52 benchmark timings.

## Reliability and next experiment

`verified-artifacts.json` records the coordinator's independent replay of four
whole-edge K52 leaf proofs, both zero-byte adaptive proofs, and all three
coverage forms. The third adaptive nonempty proof was also replayed. Raw inputs
and generated proofs stay out of Git. The separate evidence bundle is a
convenience for audit, not a global or full-case certificate.

The next attempt should be a specifically bounded continuation of
`[183]`/'s remaining four-way branches with depth/breadth and proof-size limits,
or a matched adaptive continuation on the same query. It should not be a blind
resume of the original depth-first spine or a full six-case campaign launched on
the strength of these small observations.
