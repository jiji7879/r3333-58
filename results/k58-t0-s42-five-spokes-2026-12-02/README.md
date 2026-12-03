# K58 T0 cube 442, support S42: checked local Lean milestones

## Outcome

The supplied restart bundle is now reproducible in the repository's Lean
4.33.1 environment. The local implication `K58.S42.fiveSpokes` compiles and
has exactly the standard foundational axioms
`[propext, Classical.choice, Quot.sound]`.

> **Update, 2026-12-03.** The K14 common-neighbour obstruction is now proved in
> `K58.S42K14.k14ThreeColourBound_core` and its concrete exclusion form. See
> [the K14 proof package](../k58-k14-three-colour-2026-12-03/README.md).
> The original T0 placement and degree transport remain the open part of the
> S42 application; no parent or ledger status changes.

Two small integration steps were added:

* `K58.S42.good_of_triangleFree` derives the bundle's ordered `Good` predicate
  from the project's symmetric `TriangleFree` definition.
* `K58.S42.fiveSpokes_of_triangleFree` states the same five colour-2 equalities
  directly for `EdgeCol (Fin 58) 4`, with the local `Inputs` still explicit.
* `K58.three_zero_spokes` proves the matching-spoke counting premise in general:
  if $s\ne0$, $h\in N_s(v)$ and $|N_s(v)|=14$, then at least three vertices of
  $N_s(v)\setminus\{h\}$ are colour-0 neighbours of $h$. Its proof uses the
  existing sharp `K58.mixture` bound twice and the four-colour partition of the
  remaining thirteen vertices.

The local conclusion is

$$E(17,51)=E(30,51)=E(34,51)=E(44,51)=E(45,51)=2.$$

## Scope and remaining gap

S42 was already an excluded support. This package adds **no parent closure**,
changes no ledger count, and does not prove the full T0 support exclusion from
the campaign's graph definitions.

The remaining mathematical bridge is:

1. Instantiate every field of `K58.S42.Inputs` from the actual T0 both-red
   placement (including the pinned A template, B/C memberships, last cell, and
   private colour-1 spokes).
2. Use `three_zero_spokes` and the placement geometry to obtain the three
   matching spokes in $C\setminus(A\cup B)$ at each centre, hence derive
   $E(1,51)=E(2,51)=2$.
3. Supply and instantiate the K14 common-neighbour theorem that turns those
   facts and the five forced spokes into a contradiction.

Only the general counting ingredient in step 2 and the graph-definition bridge
are formalized here. The K14 theorem and the actual T0 instantiation are not.

## Reproduction

From the repository root:

```sh
cd results/k58-t0-s42-five-spokes-2026-12-02
python3 verify.py
cd ../../lean
bash build.sh
```

The Python verifier needs no SAT solver. It checks the uncompressed original
projection against SHA-256
`7e168e09b0e106205763f6369804a02187496c3d201504bf00723372b77d0ab8`,
the original-clause selection, 67 physical edge domains, 71 triangle clauses,
the five-spoke cap, all 75 LRAT additions ending in the empty clause, and all
139 single-deletion models.

Observed verifier output:

```text
Verified 139 clauses in the original S42 projection, 75 LRAT steps and 139 single-deletion models.
Verified 67 physical edge domains, 71 single-colour triangle clauses and one five-spoke cap at vertex 51.
```

## Provenance

Input attachment: `K58_T0_S42_Lean_restart.zip`, SHA-256
`4869e6318cd3ccb0d40bd865876390680c7c2e2974287ac9649928560e2f7dec`.
The integrated `lean/K58/S42FiveSpokes.lean` is byte-identical to the supplied
source, SHA-256
`b5ab9cf10c6404f35d26a51324be7be9bc1aabb50c4fe5c17aafe755c4ac7166`.
The proof artifacts in this directory are copied unchanged from that bundle.
The bundle's README says that its own audit environment lacked Lean; the build
here supplies that missing check.
