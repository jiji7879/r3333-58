# Audit and working notes

## 1. Evidence policy

Primary-source theorem statements and exact hypotheses are required. A propagation from one
constructed homological structure to another is not accepted without a construction and a
theorem applicable to that construction. "Generalized Connes cyclic homology" is not assumed to
be cyclic operad cohomology merely because both use the word "cyclic".

## 2. Type distinction

A Chevalley–Eilenberg construction is defined for general Lie algebras; nilpotency is not needed
for its differential. The exterior-algebra / tensor-coalgebra descriptions, their grading
conventions and duality are distinct. C4 omits the construction of the operad, its distributive
structure, its coefficients, and the comparison of chain complexes. Thus both whether C4 holds
for its intended (as yet unpinned) notion of cyclic operad and whether it connects to
crossed-module homology remain open. It is not treated as refuted just because its summary is
ambiguous.

The word "cyclic operad" also differs from "algebra over a cyclic operad". In particular,
existence of the classical Lie operad would not manufacture the claimed C4 operad attached to an
individual nilpotent Lie algebra. The intended reading needs the witness and cohomology
identification explicitly.

## 3. Inventory of handover claims (not an inventory of a paper)

The supplied text has no numbered source results of its own. `claims.md` records H1–H4 as
handover propositions and C1–C5 candidates, plus unresolved citation identifiers. This is a
partial research inventory, not a claim to have audited a manuscript not supplied.

## 4. Environment checked

Lean 4.33.1 with the prebuilt Mathlib toolchain on LEAN_PATH is available. `find` and `rg`
located no ordinary operad type in core Mathlib or CSLib, and no Doi–Koppinen or cocyclic-module
class. Coalgebra/Bialgebra/HopfAlgebra APIs do exist under RingTheory. This absence constrains
implementation scope; it is not evidence about the mathematics or about libraries not installed.

## 5. Current access and concurrency

The unrelated `smx6ifr75` is left running. The new `smx6kf36h` has four independent Kimi-K3.1-Pro
members on source identification, bridge analysis and API scoping. They are not independent
checks until their reports and artifacts are checked by the coordinator.

arxiv.org returned HTTP 429 during direct searches after several successful page retrievals. No
workaround or subsequent arxiv request is being made. Crossref, zbMATH and web-search hits alone
are not proofs. A manuscript file is not required for inspecting local definitions, but source
fidelity of the two vague literature references is currently not established.

## 6. Checked nearby results (do not replace them with C4)

Getzler--Kapranov, *Cyclic operads and cyclic homology* (1995), §1.1, §3.9(b), §5.2,
§6.10 and §6.13 has been read at the author-hosted PDF. It gives:

- cyclic `S`-modules whose arity-`n` component carries `S_{n+1}`, not merely `S_n`;
- `HA_i(P,A)` as nonabelian left derived functors of `λ(P,A)`, requiring a **pair** `(P,A)`;
- cyclicity of the standard Lie operad, so an arbitrary Lie algebra can be a `Lie`-algebra;
- in the Lie case, `CB_n(Ψ,g) ≅ C_n(g,g)`, `CC_n(Ψ,g) ≅ C_{n+1}(g,k)`, and
  `CA_n(Ψ,g) = ker(W_n : g⊗Λ^n g → Λ^{n+1}g)`; all without a nilpotency premise;
- Proposition 6.13 for the cyclic cohomology of the **bar coalgebra** `B(P,A)` over `BP`.

This gives the accurate replacement for the structural half: the classical cyclic Lie-operad
already applies to Lie algebras more generally. Nilpotency is not used to produce it. The
remaining comparison to an independently introduced generalized Connes invariant of crossed
modules is wholly untouched. Degrees and homology/cohomology variance in the replacement matter.

Rangipour--Sütlü, Documenta Math. 17 (2012) 483--515, fixes finite-dimensional complex Lie
algebras. Definition 6.1 gives cyclic cohomology with right-left SAYD coefficients via the total
complex `(C(g,V), ∂CE+bK)`, and Theorem 6.2 gives `HP•(g,V) ≅ HP•(U(g),V)`. The main coefficient
input is SAYD/AYD compatibility, not nilpotency. Their `V` must be specified, as must the
locally-conilpotent coaction and, where used, unimodularity. The word "nilpotent" in the supplied
material must not substitute for these hypotheses.

Casas--Casado--Khmaladze--Ladra, HHA 16(2) (2014), 143--158, Theorem 3.4, gives left
adjunction for a universal-enveloping crossed-module functor. Theorem 4.7 identifies the
categories of left modules over a Lie crossed module and its universal enveloping crossed module.
This is a plausible bridge to the associative crossed-module homology literature, but it is
still not a homology isomorphism or a cyclic-operad interpretation. Donadze--Inassaridze--
Khmaladze--Ladra, JNCG 6 (2012), 749--771, concerns associative crossed modules, not arbitrary
Lie crossed modules without that further step.

No supplied literature link explicitly connecting λ-cohomology/operad theory to a *cyclic operad
on every nilpotent Lie algebra* has been found. The vague "Alekseev et al." first citation is
not identified. Alekseev--Meinrenken's Weil algebra occurs in Rangipour--Sütlü as a mixed-complex
example, not as that hint. No exact "three-person chess" primary source is asserted identified.

## 7. Independent arithmetic and code boundaries

The Heisenberg bracket and CE matrices are recomputed by our own script over Q, F2 and F3, with
Betti `(1,2,2,1)` and matrix ranks `(0,1,0)`. The GK one-dimensional abelian model has degrees
0--2 CA dimensions `(0,1,0)` and CC dimensions `(1,0,0)`. This establishes that shorthand
"the same cyclic homology" must distinguish which complex and degree are intended. It does not
prove that C4's independently introduced generalized Connes construction is distinguishable.

Lean confirms eight scalar/index helper statements and one ordinary nilpotence equivalence.
No project external axiom has been declared. The exact source text itself is not re-proved by
Lean; it is a cited input for the nearby positive interpretation only.

## 8. Two other scoped conclusions

Nilpotent finite-dimensional Lie algebras have vanishing Killing form: with `g^(0)=g` and
`g^(i+1)=[g,g^i]`, assume `g^(c+1)=0`; each adjoint map lowers the filtration, so
`((ad x)(ad y))^(c+1)=0`, and its trace is zero. Full proof in `checks/killing-form-proof.md`.
For a nonzero g, this disqualifies only its Killing form for the nondegenerate End-operad
construction. It does not decide whether any other cyclic operad realizes C4.

Martin Markl's Def. 2.2 specifies a distributive law by rewriting the two constituent operations;
Thm. 4.5 proves a Koszulness conclusion. It cannot silently supply the omitted "with a
distributive operad structure" clause or the intended cohomology equality.

## 9. Swarm review and acceptance boundaries

Checked and accepted four reports of `smx6kf36h`: m4/d1 identifies two genuine but incompatible
records matching the source fragments, m1/d2 distinguishes associative crossed modules,
universal-enveloping adjunction and periodic SAYD comparison, m2/d3 verifies the explicit GK/CE
near-match, HA-vs-HC finite output and Killing-form obstruction, m3/d4 verifies current Lean APIs.
The API and finite verification commands were rerun by the coordinator. No report says C4 is
false or that an unindexed reference is impossible. Their acceptance does **not** upgrade the
status of the unresolved candidate.
