# The K14 three-colour common-neighbour bound in Lean

## Result

The repository now contains a complete Lean 4.33.1 proof of

$$|N_c(u)\cap N_c(v)|\le 4$$

for every triangle-free three-colouring of a fourteen-point finite type, every
pair of distinct vertices $u,v$, and every colour $c$. Common neighbours exclude
$u$ and $v$ themselves.

The main declarations are:

* `K58.S42K14.k14Exclusion` — the concrete exclusion of a colour-0-independent
  five-set of common colour-0 neighbours of two distinct vertices;
* `K58.S42K14.k14ThreeColourBound_core` — the arbitrary finite-type,
  arbitrary-colour bound above;
* `K58.S42K14.excluded_of_inputs_three_core` — the S42 application, with its T0
  placement inputs kept explicit.

All three have only the standard foundational axioms
`[propext, Classical.choice, Quot.sound]`. The final proof contains no `sorry`,
no `native_decide`, and no project-specific axiom. The finite search itself,
`K14Core.core`, has the smaller axiom set `[propext, Quot.sound]`.

## Proof architecture

| integrated module | role |
| --- | --- |
| `lean/K58/K14Core.lean` | complete forward-filter search over attachment matrices, with a proved soundness theorem; exhaustive kernel evaluation covers all four skeleton cases |
| `lean/K58/K14Base.lean` | colour-degree cap five, the exact $2,2,3$ residual split, five-cycle and density lemmas |
| `lean/K58/K14Structure.lean` | both-colour residual descriptions and exact colour-$d$ neighbourhoods |
| `lean/K58/K14Cyc.lean` | colour-cycle transport of the five-cycle theorem |
| `lean/K58/K14Residual.lean` | $C_5+C_5$ structure for all three required five-point sets |
| `lean/K58/K14Transport.lean` | transport of the finite bound between a 14-element type and `Fin 14` |
| `lean/K58/K14Reduction.lean` | palette normalization and reduction from the concrete exclusion to the accepted bound |
| `lean/K58/K14Final.lean` | full residual and $P$-cycle labelling, column caps, `colOK`/`compat` discharge, and final instantiation of the finite core |
| `lean/K58/S42K14Audit.lean`, `S42K14Three.lean` | the exact bound definitions and S42 four-palette transport |
| `lean/K58/K14Sharp.lean` | kernel-checked sharpness controls |

The proof does not rely on a SAT solver return code. Earlier SAT experiments
suggested the finite search, but the accepted artifact is the constructive Lean
search and its independently replayed kernel evaluation.

## Exact scope

This proves the K14 obstruction, not the global Ramsey upper bound and not a
new parent case. The final S42 corollary still takes as hypotheses:

* `(nbr G 51 2).card = 14`;
* `G.col 1 51 = 2` and `G.col 2 51 = 2`;
* red-A membership of the five endpoints, along with `S42.Inputs` and global
  triangle-freeness.

Those placement facts must still be transported from the historical T0 input
using the separate five-spoke/centre-edge work. No ledger count changes.

`K14Sharp` supplies two necessary-condition controls checked by ordinary kernel
`decide`: a three-coloured `K13` with five common colour-0 neighbours and a
four-coloured `K14` with five. Thus fourteen vertices and three colours cannot
be relaxed in the theorem as used here.

## Reproduction

From the repository root:

```sh
cd lean
bash build.sh
cd ..
LEAN_PATH="$PWD/lean:$LEAN_PATH" lean results/k58-k14-three-colour-2026-12-03/verify_axioms.lean
```

The build compiles every module in `lean/order.txt` and then prints the
registered axioms, including the three main declarations and both sharpness
controls. It needs no SAT solver. The finite-core evaluation is the expensive
step: an isolated replay took about 65 seconds and 10.5 GB maximum RSS on this
VM; importing the resulting `.olean` avoids repeating that cost.

## Provenance

The checked attack proceeded through swarms `smx6oh1f4`, `smx6q0vta`, and
`smx6srsqi`. Structural and transport results were retained only after
independent Lean replay. The final integrated source is based on
`.ultramath/smx6srsqi/m2/K14Final.lean`, source SHA-256
`8d87b1e75a1455974df2d27b60c66fd8d5e413839b36d8bb8f20f2576b1d6a4e`, with
only module imports changed for repository layout. Its independent rebuild
completed in 23.5 seconds and printed the standard foundational axiom set for
all three main declarations.
