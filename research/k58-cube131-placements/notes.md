# Working notes

Outer bundle `.scratch/k58-131-2026-12-03/bundle` and both nested hash manifests
pass. Pilot reduced formula: 104,950 variables / 226,505 clauses, SHA-256
c7802a12efac76d3f7b9ce46c8bc8c2fd04379c1fc07f2c4014d18291c8ecf9b.
Full formula: 158,445 variables / 468,335 clauses, SHA-256
0c89c4e6d65a95b4b872cf7c698539a04d05a2d88fdb3a2530a1bd27cb95d538.
`evidence131/verify.py --jobs joint131/jobs` passes with alternative models
failing local agreement; this is not a joint UNSAT certificate. The campaign
goal remains a checked exact refutation, not a faster timeout.

1. Accepted scope audit (m8): all 6,364 guarded contact clauses contain a
positive literal absent from the reduced formula. The 519 such variables have
positive occurrences only, so any reduced model extends by setting them true.
Thus reduced + contacts is equisatisfiable with reduced; first-full has no such
free positive literal. This is not a placement closure.

2. Accepted SAT countermodels (m3): the advertised reduced jobs for
38d/120:14b/111, 38d/120:14c/201 and 38d/120:14e/102 are satisfiable.
Independent full-clause validation confirms every model, exact supports,
15-regularity, triangle-freeness and all root matchings. Their red-independent
sets have sizes 18, 19 and 18, so the models are not good four-colourings.
Any closure here must add non-red structure or valid global alpha constraints;
re-running the reduced formulas alone cannot prove UNSAT.

3. Strengthened control is SAT (m5, independently replayed): `first-strengthened.cnf`
has a model satisfying all 630,510 clauses and all 435 edge matchings, with
alpha(red)=16, alpha(D)=13, codegree cap 12 and zero expansion violations.
The independent-set/matching route cannot close pilot 14b/111; full four-colour
completion remains open. Related provenance and corrected global-cap audits are
in smx71kety/m6 and m4.

4. Added non-closure audits (Ultramath smx7co87u, accepted after replay). The
   second recommended red job is satisfiable: 4bc_111_guarded has 512,876
   clauses and an independently checked full assignment. The actual round-4
   14b chain model satisfies all 858,965 clauses of its exact input. Both clean
   red models tested against the full four-colour job have independently replayed
   non-extension proofs (26/41-clause cores). These are individual graph
   exclusions, not placement closures. See
   ../../results/k58-cube131-round4-audit-2026-12-03/README.md.

5. Proved and compiled K58.T0K14.nonred_link_card, commonNbr_le_four and
   common_support_le_four. Thus the at-most-four guarded common-support clauses
   are consequences of the proved K14 bound and balanced T0 degree caps. Also
   integrated T0Transport: the explicit chart supplies redLink1 and the 14-point
   link; only its two centre spokes remain outside that wrapper. Both modules
   have standard axioms; no S42 placement is thereby closed.

6. Built and validated first-full-k14-all-centres: 198 new gates and 59,180 new
   clauses at 22 outside-core centres. The 468,335 base-clause body is an exact
   prefix; no new auxiliary variables; output 527,515 clauses. The independent
   literal decoder and complete gate comparison PASS. See
   ../../results/k58-t0-k14-clause-semantics-2026-12-03/README.md. A 1,200 s
   CaDiCaL attempt reached 7,769,006 conflicts with exit 0 and no verdict. Its
   trace is incomplete and is not a proof; the cube remains open.

7. Mechanical coverage audit: the 41 ledger strata match Plans.lean. Twenty are
   recorded closed (13 replay, 7 ledger exclusions) and 21 are open. The two
   residual perfect-balance strata are (15,14,14,14)/T--- (308 rows) and /U---
   (73 rows). The other 19 open strata (11,204 rows) are precisely the external
   obligation behind the reported 39/41 claim, not exclusions replayed here.
   Independently replayed the only complete in-tree hash-bound wave-a panel:
   400/400 s VERIFIED, on a 30-vertex local projection only. See
   ../../results/k58-root-family-evidence-audit-2026-12-03/COVERAGE.md.
