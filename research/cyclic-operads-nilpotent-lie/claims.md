# Claims inventory — partial, from handover (2026-12-02)

This is not a reproduction of a complete supplied manuscript. It inventories the handover itself.

| ID | Location | Statement | Proof | Depends on | Role/status |
|---|---|---|---|---|---|
| H1 | implication | Geometry admitting generalized cyclic homology on cofree coalgebra implies nilpotent Lie algebras carry cyclic operads computing it | none supplied | geometry scope; coefficient ring; CE-vs-coalgebra id; operad definition | main, **unsupported** |
| C1 | intended background | Nilpotent Lie algebra gives Doi–Koppinen cocyclic module | none supplied | exact reference; entwining/module hypotheses | open prerequisite |
| C2 | intended background | Its Chevalley–Eilenberg complex admits Hopf-cyclic structure with stable anti Yetter–Drinfel'd coefficients | none supplied | C1; coefficient hypotheses; homology directions | open prerequisite |
| C3 | intended computation | Characteristic-zero bicomplex has SBI, computes generalized Connes homology and compares to Lie-algebra homology | none supplied | C1–C2; precise iso | open prerequisite |
| C4 | intended conjecture | Every nilpotent Lie algebra has cyclic operad with a distributive structure whose derived cohomology computes generalized Connes cyclic homology of its CE complex as cofree coalgebra | no construction | all above; "distributive" definition | main candidate, **not established** |
| C5 | intended implication | Cyclic-operad interpretation connects crossed modules of Lie algebras to operad theory | no argument | C4 plus crossed-module theorem | repackaging, not an independent result |
| E1 | literature hint | "Alekseev et al. ... origin ... combinatorial three-person chess" | no full citation | title/authors/date/page unknown | not yet an identifiable assumption; no axiom |
| E2 | literature hint | "Generalized Connes cyclic homology of crossed modules of Lie algebras" | no full citation | title/authors/date/theorem unknown | not yet identifiable; no axiom |

No genuine numbered result R is asserted in the supplied handover. Repository R labels only search for
matching text; no complete thrown-away proof existed to retrieve.

## Independently obtained source and local results

| ID | Location | Statement | Status / scope |
|---|---|---|---|
| L1 | independent proof | Every finite-dimensional nilpotent Lie algebra has zero Killing form | proved via the nilpotent adjoint-product filtration and trace; blocks only the Killing/End shortcut, not C4 |
| L2 | own scalar CE computation | Heisenberg CE ranks `(0,1,0)`, Betti `(1,2,2,1)`; one-dimensional GK CA/CC dimensions `(0,1,0)` / `(1,0,0)` | independently computed exact finite models; no generalized-Connes extrapolation |
| L3 | GK §§3.9, 6.4–6.5, 6.10 | In char 0, cyclic Lie homology is computed by the CE wedge-kernel for every Lie algebra | faithfully checked positive nearby theorem, no nilpotent/crossed-module/generalized-Connes strengthening |
| E3 | Getzler–Kapranov, 1995, Zbl 0883.18013 | Cyclic operad, derived HA, CE complexes, bar-coalgebra duality | primary PDF and quoted passages checked; no Lean axiom admitted |
| E4 | Rangipour–Sütlü, Documenta 17 (2012), DOI 10.4171/dm/373 | SAYD cyclic cohomology of finite-dimensional complex g, periodic comparison to U(g) | primary Def.6.1, Thm.6.2 and coefficient hypotheses checked; no Lean axiom admitted |
| E5 | Casas et al., HHA 2014, DOI 10.4310/HHA.2014.v16.n2.a7 | Lie crossed universal enveloping, adjunction/module equivalence | primary Theorems 3.4/4.7 checked; not a homology or operad comparison |
| E6 | Donadze et al., JNCG 2012, DOI 10.4171/JNCG/104 | Associative crossed-module cyclic/cotriple-cyclic homology and exact sequences | char-0 hypotheses relevant; not proved for Lie crossed modules through mere terminology |
| E7 | Markl, AIF 1996, DOI 10.5802/aif.1516 | Operadic distributive laws and Koszulness | Def.2.2/Thm.4.5 checked; no cyclic comparison |
