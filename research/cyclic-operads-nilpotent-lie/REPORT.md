# Status of the nilpotent-Lie / cyclic-operad project

**Status: partial, main conjecture unresolved and not established by the handed-over proof.**
The definite result is a source/type audit plus independently checked finite models. Nine Lean
helper results compile, without `sorry`, custom axioms or `native_decide`. C4/C5 do not yet have a
faithful formal statement because their main definitions and comparison map are missing. This is
not a refutation of C4/C5, and no publication or complete-manuscript audit can be claimed.

## 1. Paper and scope

The handover gives an implication from cofree-coalgebra homology to cyclic operads on nilpotent
Lie algebras, intended C1–C5, and two incomplete literature hints. It supplies no manuscript,
precise operad definition, generalized-Connes construction or prior Lean code. The K58 tree in
this repository is unrelated and was left untouched. The supplied social-source framing is not
a mathematical argument, and no unverified inference was propagated.

Four Ultramath members audited the first citation, second citation, C4's type structure, and the
local Lean APIs independently (`smx6kf36h`). All four bounded reports were read and checked by
the coordinator and accepted; in particular this accepted **audit scope**, not C4.

## 2. Main results and proof strategy

### A. A real positive nearby theorem (E3, not a new C4 proof)

Over a characteristic-zero field, let \(P=\mathrm{Lie}\), the standard cyclic Lie operad, and
\(A=\mathfrak g\), any Lie algebra over it. Getzler–Kapranov §3.9(b) says \(\mathrm{Lie}\) is
cyclic; §6.4 says it is Koszul; Prop. 6.5 computes \(HA(P,A)\) by \(CA(\Psi,A)\); §6.10 gives
\[
CB_n(\Psi,\mathfrak g)\cong C_n(\mathfrak g,\mathfrak g),\qquad
CC_n(\Psi,\mathfrak g)\cong C_{n+1}(\mathfrak g,k),
\]
and \(CA_n(\Psi,\mathfrak g)=\ker W_n\) for
\(W_n(g_0\otimes(g_1\wedge\cdots\wedge g_n))=g_0\wedge\cdots\wedge g_n\).
Thus **Getzler–Kapranov Lie cyclic homology is computed, in the source's conventions, by the
homology of the kernel of the CE wedge map**. Nilpotency is not used. This is a faithful
replacement for the structural half, not an identification with the missing generalized-Connes
or crossed-module theory.

The derived functor needs the pair \((P,A)\) and an almost-free resolution; it is not derived
cohomology "of a cyclic operad" by itself. Prop. 6.13 compares the different \(HC(P,A)\) with
cyclic cohomology of the **bar coalgebra** \(B(P,A)\) over \(BP\), not immediately with HA or
the undefined generalized-Connes invariant.

### B. C4's missing proof obligations

Before C4 can be checked or Lean-formalized, supply:

1. \(P_\mathfrak g\) with cyclic \(S_{n+1}\)-actions compatible with operad composition, not just
   a cyclic/cocyclic module; distinguish an operad from an algebra over one.
2. The operands and rewriting map for "distributive operad structure" (E7 Def. 2.2), if intended;
   Markl Thm. 4.5 yields Koszulness, not cyclicity or cohomology comparison.
3. \(A\), coefficient representation, resolution and derived functor, with variance and degree
   conventions. Specify the quantifier order: \(P=\mathrm{Lie}\) uniform in \(\mathfrak g\), or a
   new \(P_\mathfrak g\) chosen per nilpotent \(\mathfrak g\).
4. The coalgebra category (chain CE versus cochain CE, graded cocommutative/conilpotent versus
   coassociative), differential/coaugmentation, and the comparison with \(B(P,A)\).
5. A definition of generalized-Connes homology of a specified crossed module/geometric object,
   and an explicit graded map or quasi-isomorphism to the chosen operadic complex.


The source does not determine these underneath the word "cyclic", and a Lean implication which
merely hypothesizes the wanted operad and iso would be circular, not a proof.

### C. Hopf-cyclic and crossed-module hypotheses kept distinct

Rangipour–Sütlü (E4) fix finite-dimensional complex \(\mathfrak g\) and right-left SAYD/AYD
coefficients \(V\), not nilpotence. Def. 6.1 gives cyclic cohomology by the mixed CE total complex;
Thm. 6.2 gives \(HP^\bullet(\mathfrak g,V)\cong HP^\bullet(U(\mathfrak g),V)\) (periodic).
Locally-conilpotent coefficient coactions occur in Prop. 5.10 and must not be confused with
nilpotency of \(\mathfrak g\). Trivial-coaction reduction to Lie homology in Remark 6.3 is periodic.

Casas et al. (E5 Thm. 3.4/4.7) furnish universal-enveloping adjunction and module equivalence
for Lie crossed modules. Donadze et al. (E6) study cyclic/cotriple-cyclic homology of associative
crossed modules, with characteristic-zero cotriple hypotheses. Composing the constructions can
suggest a candidate, but neither publication proves the desired operadic identification.

## 3. Issues

| ID | Kind/severity | Status and exact evidence |
|---|---|---|
| I1 | citation / major | E1 remains unverified. Search fragments lead to **Heuer et al.**, *Chained permutations…inspired by three-person chess* (2017), finite rook/ASM combinatorics, and **Mac Lane**, *Origins of the cohomology of groups* (1978), different subject/single author. Neither is an identification of the intended source. E2's exact title was not identified by the searches. Missing full text/indexing prevents a universal nonexistence claim. |
| I2 | gap / fatal to the proposed implication | No cyclic operad composition, distributive law, generalized-Connes object or comparison map is supplied. The known broad GK near-match makes clear how much is omitted. **Not a counterexample to C4 itself.** |
| I3 | ambiguity / major | \(P\) versus a \(P\)-algebra; CE chain versus cochain; \(P\) fixed or chosen per g; homology versus cohomology. All must be pinned before formalization. |
| I4/I7 | missing coefficients / major | SAYD/AYD coefficients, local-conilpotent coactions, finite-dimensional complex g and periodic-only comparison are additional data. Nilpotency does not supply them; the cited constructions largely do not need nilpotency. |
| I5/I8 | comparison error / major boundary | C4/C5 interchange HA, HC and the generalized target without proving equality. The one-dimensional calculation below already disproves one naive identification. |
| I9 | variance/index / major | GK has \(CC_n\cong C_{n+1}\) and bar-coalgebra cohomology in Prop. 6.13; these shifts and duals cannot disappear in notation. |

A nilpotent finite-dimensional g also has vanishing Killing form, since \((\mathrm{ad}\,x)(\mathrm{ad}\,y)\) lowers the lower-central filtration and is nilpotent. That blocks the specific End-operad/Killing-form shortcut for nonzero g, not other cyclic operads or nondegenerate invariant forms. This is a scoped mathematical obstruction, not C4 falsity.

## 4. Reproduction


| Item | Expected (exact) | Observed | Verdict |
|---|---|---|---|
| Heisenberg CE over Q | ranks `(0,1,0)`, Betti `(1,2,2,1)` | same | agree, complete example |
| Same direct sign controls over F2, F3 | ranks/Betti as above | same | agree for these controls only, no arbitrary-characteristic generalized cyclic claim |
| Bracket properties | skew symmetry, Jacobi, z central, `[x,y]=z≠0` | all true | agree, finite model |
| One-dimensional rational-line GK CA/CC, degrees 0–2 | dims `(0,1,0)` / `(1,0,0)` | same, independently enumerated kernels | agree, complete finite example |
| Generalized-Connes/operadic equality | explicit comparable complexes | none supplied | **not reproducible / unresolved** |

`check_heisenberg_ce.py` computes CE coefficients on all basis inputs, signs, Jacobi,
matrix products and ranks, including repeated arguments. `check_gk_one_dimensional.py`
independently enumerates exterior powers and wedge kernels. For \(\mathfrak g=\mathbb Q e\) with
zero bracket, \(HA_0=0\), \(HA_1=\mathbb Q\) and \(HA_n=0\) for \(n\ge2\), while
\(HC_0=\mathbb Q\) and \(HC_n=0\) for \(n\ge1\). This prevents silently identifying HA with HC,
but says nothing about the missing generalized-Connes target.

## 5. Lean status

| Scope | Declarations | Proof/status |
|---|---|---|
| Heisenberg algebra | `bracketCoeff_{jacobi,central,antisymm}` | proved for every displayed finite index case, kernel reduction (`decide +kernel` for Jacobi only); no `native_decide` |
| CE matrix | `firstDifferential_mulVec`, `second_comp_first`, `image_firstDifferential`, `exteriorDimensions` | proved, explicit rational matrices and exact image |
| Ordinary nilpotence | `Paper.Scope.nilpotentPremise_iff` | proof using `LieModule.isNilpotent_iff`, exact self-module premise; inserts no finiteness/characteristic assumption |
| GK finite boundary | `Paper.Boundary.no_identification_C0_C1` | direct `Fin 0` vs `Fin 1` index-type non-equivalence, **not** generalized-Connes non-isomorphism |
| C1–C3 | not formalized | coefficients and different structures not pinned |
| C4/C5 | **not formalized** | cyclic operad, generalized-Connes theory, distributive law and comparison would first have to be defined; no `def *_statement` is offered as a pretended substitute |

The nine required `#print axioms` records show only subsets of `propext`, `Classical.choice`,
`Quot.sound`. `Paper/External.lean` declares **no axiom**. This is a helper-proof audit, not a
pure-kernel formalization of the cited deep theorems.

## 6. External assumptions

There are **no `external_*` axioms or unproved project hypotheses** in the Lean audit. E3–E7
are checked background sources for the positive near-match and specification requirements, not
assumptions from which a C4 theorem was derived. Exact editions/PDF SHA-256 hashes and passages
are in `source/SOURCE.md` and `source/SHA256SUMS`.

* E3 Getzler–Kapranov (1995): cyclic operads, derived HA, CE formulas, bar coalgebra and duality; read at §1.1, §3.9(b), §5.2 and §§6.4–6.13.
* E4 Rangipour–Sütlü (2012): finite-dimensional complex g and SAYD coefficients; periodic comparison.
* E5 Casas et al. (2014): Lie-crossed universal enveloping, adjunction/module equivalence, no cohomology identification.
* E6 Donadze et al. (2012): associative crossed modules and characteristic-zero cotriple comparisons.
* E7 Markl (1996): distributive-law operands and rewriting data, Koszulness—not cyclic comparison.


E1/E2 remain unidentified; no amount of sharing words identifies them with E3–E7. Heuer/Zbl 1370.05006 and Mac Lane/Zbl 0379.18012 are catalogue records used only to diagnose the fragments.

## 7. Commands and versions

Lean 4.33.1 (`819816b2e0a3bf405af45ae5c7af2491d8f5bee6`), prebuilt Mathlib 4.33.1
(`/opt/mathlib` tool pin; the installed tree has no Git commit information available). From this
folder run:

```sh
bash checks/run.sh
```

Actual final result: **exit 0**, after source hash checks, both numerical reproduction scripts,
a clean `lean/.build` rebuild of `Defs`, `Scope`, `Boundary`, `External`, `Audit`, and audit output
in `lean/audit.txt`. The independent Lean API audit `smx6kf36h/m3/verify.sh` also passed on
rerun, and the separate member finite checker matched the dimensions. Full log: `checks/run.log`.

No arXiv/API workarounds were used; arxiv.org had returned HTTP 429 during earlier direct
searches. No third-party author program was executed. No general C4 proof, complete CE
coalgebra theory or Lean code for E3–E6 was produced.

## 8. Not done / useful next step

The exact intended E1/E2 are not recovered. No reader should claim C4 is false: the obstruction
is an unfinished type/specification and an unfound comparison, not a countermodel. The full Heuer
article was not obtained; its primary abstract and bibliographic subject do not support the
handover attribution. Some metadata endpoints were rate-limited or human-checked and were not
retried or worked around.

For further work, either provide the exact manuscript/identifiers or start with \(P=\mathrm{Lie}\),
\(A=\mathfrak g\) and the explicit GK kernel complex, then **independently define the intended
generalized-Connes target and a comparison map** (including degree shifts). Any distributive-law
clause remains a separate construction. A cyclic/Hopf-cyclic object alone closes none of these
obligations.
