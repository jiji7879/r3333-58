# Lemma D: single-sender residual and tightness

## Result and scope

This direction proves a new colour-location strengthening of the one-sender
attachment consequence. It does **not** reprove the completed `D_k` audit,
change a production ledger, close a frozen parent, or run a SAT solver.

Fix a triangle-free edge-four-colouring, distinct vertices `x,p`, and a colour
`c` different from `d = col(x,p)`. Write

- `Z_v = N_c(v)`;
- `C = N_d(x) ∩ Z_p`, the refined endpoint part;
- `O = Z_p \ Z_x`, the partner's outside neighbourhood;
- `R = O \ N_d(x)`, the outside points in a central colour other than `d`;
- `I = Z_p ∩ Z_x`, the common neighbourhood.

The main theorem `K58.degree_add_overlap_add_residual_le` proves, over the
natural numbers and without truncated subtraction,

$$
\deg_d(x)+|I|+|R|\le 11+|Z_p|.
$$

The cap `|Z_p| ≤ 16` gives `K58.degree_add_overlap_add_residual_le_twenty_seven`:

$$
\deg_d(x)+|I|+|R|\le27.
$$

Deleting the nonnegative residual term recovers the older coarse attachment
consequence. Retaining it is the new information: outside neighbours in a
wrong central colour consume the same slack as common neighbours. In
particular:

- `K58.critical_overlap_add_residual_le_twelve`: if `deg_d(x) ≥ 15`, then
  `|I| + |R| ≤ 12`;
- `K58.degree_sixteen_overlap_add_residual_le_eleven`: if `deg_d(x) ≥ 16`,
  then `|I| + |R| ≤ 11`;
- `K58.outside_eq_cpart_of_tight`: if
  `deg_d(x)+|I|=11+|Z_p|`, then `R=∅` and `O=C`;
- `K58.partner_sixteen_and_outside_eq_cpart_of_boundary`: if
  `deg_d(x)+|I|=27`, then `|Z_p|=16` and `O=C`.

The last two are geometric equality statements, not just cardinality bounds:
at the coarse boundary, every outside point is joined to `x` in the partner
colour `d`.

## Self-contained proof

The set inclusion `C ⊆ O` is
`K58.cpart_subset_outside`. Indeed, a member of `C` belongs to `Z_p`, and its
edge from `x` has colour `d ≠ c`, so it cannot belong to `Z_x`. All membership
arguments use `mem_nbrs`; no diagonal colour value is inspected.

The definition of `C` and `O` gives the disjoint decomposition

$$O=C\sqcup R.$$

The refined endpoint theorem already proved in `lean/K58/LemmaD.lean` gives

$$\deg_d(x)\le11+|C|.$$

The ordinary neighbourhood partition gives `|O|+|I|=|Z_p|`. Combining these
displays with `|O|=|C|+|R|` yields the main inequality immediately. The
supporting Lean proof formalizes exactly these steps as `hsplit`, `hend`, and
`hpartner` in `degree_add_overlap_add_residual_le`.

For tightness, `deg_d(x)+|I|=11+|Z_p|` forces `|R|=0` in that inequality.
Hence every member of `O` belongs to `N_d(x)`. Since always `C ⊆ O`, and
conversely an outside point belonging to `N_d(x)` belongs to `C`, this proves
`O=C`. On the numerical boundary `deg_d(x)+|I|=27`, the main inequality and
`|Z_p|≤16` force both `|Z_p|=16` and the preceding tight equation.

The formal development imports `K58.LemmaD`, not `K58.TheoremC`. It introduces
seven declarations and has no `sorry`, `native_decide`, `axiom`, or `opaque`
declaration.

## Exact source paths

All new files are confined to `.ultramath/smx4rm4m3/m4/`:

- `LemmaDSingleSender.lean`: the complete Lean development and seven axiom
  reports;
- `LemmaDSingleSender-build.log`: successful Lean 4.33.1 compilation and the
  seven axiom reports;
- `check_single_sender.py`: independent model replay, written without
  importing the previous Lemma-D audit;
- `check-single-sender.log`: output of that replay;
- `verify.sh`: one-command reproduction of both checks and the source scan.

## Independent verification

From the repository root:

```sh
export LEAN_PATH="$PWD/lean:$LEAN_PATH"
cd .ultramath/smx4rm4m3/m4
./verify.sh
```

Equivalently, the two substantive commands are:

```sh
ROOT=$(git rev-parse --show-toplevel)
export LEAN_PATH="$ROOT/lean:$LEAN_PATH"
cd "$ROOT/.ultramath/smx4rm4m3/m4"
lean -o LemmaDSingleSender.olean LemmaDSingleSender.lean
python3 check_single_sender.py
```

Every one of the seven declarations reports exactly
`[propext, Classical.choice, Quot.sound]`.

The Python replay first checks each supplied model's complete edge set and all
triangles. It then enumerates every ordered `x ≠ p` and every `c ≠ d`, using no
loop lookup, and independently recomputes `C,O,R,I`. Results:

| model | endpoint instances | `R ≠ ∅` | tight `O=C` | central degree ≥15 | central degree 16 |
|---|---:|---:|---:|---:|---:|
| good `K40` | 4,680 | 4,490 | 30 | 609 | 384 |
| good `K41` | 4,920 | 4,802 | 13 | 471 | 336 |

All 9,600 residual inequalities, the critical bounds, and all 43 tightness
instances passed. The residual test is therefore not vacuous, and it detects
many instances where the strengthened left side is strictly larger than the
old coarse left side. Minimum slack in the sharp form `11+|Z_p|` was zero in
both models. These are exact finite checks of two models, not a substitute for
the Lean proof and not evidence about an unresolved `K58` parent.

## Mathematical gap and possible use

This does not prove Lemma L and does not alter the frozen-cover counts. To use
the theorem in an exact parent formula, one must still identify instantiated
`x,p,c`, translate `R` into the parent semantics, and verify the complete set
delta; no such encoding or DRAT certificate is claimed here. The immediately
available new constraint is the overlap-plus-residual bound and, at equality,
the forced colours of all outside witnesses.
