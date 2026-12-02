# Statement and proof audit (coordinator reading)

## Scope

The Lean directory contains only elementary finite helper checks, the exact definition of
ordinary Lie-algebra nilpotence, and a finite index-type non-equivalence. No declaration claims a
cyclic operad, a cofree Chevalley--Eilenberg coalgebra, generalized Connes homology, or the
handed-over C4/C5 implication. This is intentional: those are missing definitions, not a proof
failure to hide behind a different statement.

## Exact source comparison

Getzler and Kapranov §1.1 places their cyclic-operad homology theory over a field of
characteristic zero. §5.2 defines `HA` for a pair `(P,A)` where `P` is a cyclic operad and `A`
is a `P`-algebra; it is not cohomology of `P` alone. §3.9(b) states that `Lie` is a cyclic
operad. §6.10 identifies `CB_n(Ψ,g)` with `C_n(g,g)`, `CC_n(Ψ,g)` with `C_{n+1}(g,k)`, and
`CA_n` with the kernel of `g⊗Λ^n g→Λ^{n+1}g`. These do not use nilpotence. §6.13's coalgebra
statement concerns `B(P,A)` over `BP`, not a supplied crossed-module generalized-Connes theory.
`Boundary.lean` exposes only finite vector-index semantics for that source's 0- and
1-dimensional modules; it does not assert generalized Connes non-isomorphism.

`Scope.lean`'s self-module premise is precisely `LieModule.IsNilpotent L L`; its equivalence to
`∃ k, LieModule.lowerCentralSeries R L L k = ⊥` uses the library theorem with identical binder
order. It does not insert characteristic-zero or finite-dimensionality hypotheses.

* `Heisenberg.bracketCoeff_jacobi`: all 3^4 index quadruples, no `native_decide`.
* `bracketCoeff_central` and `_antisymm`: all needed finite cases, including repeated indices.
* `firstDifferential_mulVec`: follows from dual exterior basis, with `d(z*)=-x*∧y*`.
* `second_comp_first` and `image_firstDifferential`: certify the nonzero differential and its
  rank-one image. With constants' zero differential this gives dimensions `1,2,2,1`, matching
  the independently programmed code; this does not claim full general CE architecture.
* `no_identification_C0_C1`: prohibits an equivalence `Fin 0 ≃ Fin 1`. It is a model-level
  cardinality boundary, not the false claim that two named homology theories are globally
  unrelated.
* `nilpotentPremise_iff`: exact existing definition, not a proof of a new nilpotence theorem.

## Build

Run `checks/run.sh` from `research/cyclic-operads-nilpotent-lie/`. It rebuilds after removing
only this project's generated `lean/.build`, runs `Paper/Audit.lean` and records `lean/audit.txt`.
No unproved leaf and no project axiom is allowed.
