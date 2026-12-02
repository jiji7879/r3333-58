# Sources and versions

The supplied handover text is quoted and scoped in `problem.md` (received 2026-12-02).
There is no manuscript containing the conjecture, and no source for "a distributive operad
structure" or a generalized-Connes comparison has been identified. Text search alone must not
assign the vague E1/E2 hints to one of these actual references.

## Independently read primary sources

- **E3.** E. Getzler and M. M. Kapranov, *Cyclic operads and cyclic homology*. Author-hosted
  primary PDF, file `cache/getzler-kapranov-cyclic-1995.pdf`, 29 pages, SHA-256
  `8346dec32fa81b05949d3a734f0946dc5a5940e5378edf07ec603edcb8b9361f`.
  URL: https://bpb-us-e1.wpmucdn.com/sites.northwestern.edu/dist/c/2278/files/2019/08/cyclic.pdf
  Read: abstract, §1.1–1.2, §2.1–2.3, §3.9(b), §4.5, §5.1–5.3, §6.10–6.13.
  Notes: the theory uses a field of characteristic zero and derives cyclic homology for a pair
  `(P,A)`, not an operad alone. No nilpotence condition is present in §6.10.
- **E4.** B. Rangipour and S. Sütlü, *Cyclic cohomology of Lie algebras*, Documenta Math. 17
  (2012), 483--515. Primary PDF `cache/rangipour-sutlu-cyclic-cohomology-lie-2012.pdf`.
  DOI: https://doi.org/10.4171/dm/373; primary PDF: https://ems.press/content/serial-article-files/26153
  Read: abstract, introduction, Proposition 5.8 and Definition 5.9 through Corollary 5.14, and
  Definition 6.1 through Remark 6.3. Scope: finite-dimensional complex Lie algebras and
  specified SAYD/AYD coefficients. It uses nilpotence nowhere in its principal hypothesis;
  "locally conilpotent coaction" is not the same as nilpotence of the Lie algebra.
- **E5.** J. M. Casas, R. F. Casado, E. Khmaladze and M. Ladra, *Universal enveloping crossed
  module of a Lie crossed module*, Homology, Homotopy and Applications 16(2) (2014), 143--158,
  DOI [10.4310/HHA.2014.v16.n2.a7](https://doi.org/10.4310/HHA.2014.v16.n2.a7). Primary PDF
  `cache/casas-et-al-universal-enveloping-2014.pdf`. Read abstract, Theorem 3.4 and Theorem 4.7.
  Scope: crossed modules of Lie algebras and universal-enveloping associative crossed modules.
- **E6.** G. Donadze, N. Inassaridze, E. Khmaladze and M. Ladra, *Cyclic homologies of crossed
  modules of algebras*, J. Noncommutative Geom. 6 (2012), 749--771,
  DOI [10.4171/JNCG/104](https://doi.org/10.4171/JNCG/104). Primary PDF
  `cache/donadze-et-al-crossed-modules-2012.pdf`. Read abstract/introduction; the algebra objects
  are associative, so E5 or another explicit bridge is needed before applying it to Lie ones.

## Unidentified citations

E1 ("Alekseev et al. ... origin ... three-person chess") and E2 ("Generalized Connes cyclic
homology of crossed modules of Lie algebras") remain unlocated as exact publications. There
is no inference from E5/E6 sharing words with E2 that they are that missing reference. A
catalog search by exact/consolidated title words did not identify E2. arxiv.org later returned
HTTP 429; no workaround was used. zbMATH query `ti:cohomology ti:origin*` (2026-12-02) did not
identify E1 (this is only a negative query, not evidence that no such source exists).

`External.lean` declares **no external axiom** at this stage. Nearby theorems E3--E6 are kept as
sourced background, never silently used to prove C4/C5. They must be formalized before any proof
certificate depending on them is announced.

- **E7.** M. Markl, *Distributive laws and Koszulness*, Annales de l'Institut Fourier 46
  (1996), 307--323, DOI [10.5802/aif.1516](https://doi.org/10.5802/aif.1516). Primary PDF
  `cache/markl-distributive-laws-1996.pdf`. Definition 2.2/Theorem 2.3 use rewriting data relating
  two operands; Theorem 4.5 proves Koszulness of the composite, not a cyclic operad or a
  generalized-Connes comparison.

Catalogues used for version identification: Getzler--Kapranov is Zbl 0883.18013 (query
`ti:"Cyclic operads and cyclic homology"`, 2026-12-02); Rangipour--Sütlü is Zbl 1307.17024
(`ti:"Cyclic cohomology of Lie algebras"`). Heuer et al. is Zbl 1370.05006 and Mac Lane
Zbl 0379.18012. These catalog records complement, not replace, the primary texts above.
