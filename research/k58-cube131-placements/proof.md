# Cube 131: verified status and remaining bridges

**Status: NOT YET — goal #1 is open.** `ledger gate` reports
`NOT YET: the goal #1 is open`. No cube-131 placement, parent, family or global
Ramsey bound has been closed in this session.

## Established

1. K14 now justifies the encoder's guarded common-support cap. Three declarations
   in `lean/K58/T0K14.lean` compile with only the standard foundational axioms.
   `common_support_le_four` applies in a 14-point non-red neighbourhood; the
   arithmetic wrapper derives that link size from the T0 degree caps.
2. `lean/K58/T0Transport.lean` proves the A-red-link and link-cardinality parts of
   an explicit `T0Chart`. Its S42 exclusion still needs both centre edges at 51
   to be colour 2. The 139-clause finite core supplies the five endpoint spokes,
   not those two centre edges.
3. The second recommended red job, `4bc_111_guarded.cnf.gz`, is SAT. Its full
   assignment satisfies all 512,876 clauses of the exact hash-bound input. The
   selected round-4 and terminal 14b models also pass clause-by-clause checks.
   Two distinct clean red graphs have short, independently replayed proofs of
   non-extension into the full four-colour pilot. This excludes those two graphs,
   not their parent placement. See `../../results/k58-cube131-round4-audit-2026-12-03/`.
4. The all-centre K14 extension adds 59,180 clauses at 198 gates over 22
   outside-core vertices. Every added literal was decoded and compared against
   the complete expected gate family. The base clause bytes are preserved after
   the header's count update. See
   `../../results/k58-t0-k14-clause-semantics-2026-12-03/verification.json`.
5. The 41 ledger strata match the records in `Plans.lean`. The mechanical evidence
   accounting has 20 recorded closed strata (13 replay + 7 profile/template
   exclusions) and 21 open strata. Under the reported 39/41 mapping, the two
   residual perfect-balance strata are `(15,14,14,14)/T---` (308 rows) and
   `(15,14,14,14)/U---` (73 rows). The other 19 open strata / 11,204 rows are
   precisely the external evidence obligation. No CNF+DRAT set for those 19
   exclusions is present. The 400 local wave-a projection proofs independently
   replayed to `s VERIFIED`, but close no family. See
   `../../results/k58-root-family-evidence-audit-2026-12-03/COVERAGE.md`.

## Checks and negative results

- Targeted Lean builds and axiom checks passed for the three cap declarations and
  all main transport declarations: only `propext`, `Classical.choice` and
  `Quot.sound`; no `sorryAx` or `native_decide`.
- The accepted SAT-audit `reproduce.sh` passed, including seven implication
  proofs and the clean-red pinned non-extension proofs.
- The extended-formula independent literal verifier passed all 59,180 clauses.
- CaDiCaL 2.1.2 ran for 1,200 seconds on that exact 527,515-clause extension:
  7,769,006 conflicts, exit 0, no answer. This is UNKNOWN. The truncated DRAT
  trace remains only in `.scratch/` and is not evidence.
- The complete `lean/build.sh` exited 0. After the final transport registration,
  `lean/K58/Check.lean` was explicitly recompiled again with exit 0 and printed
  the new cap and transport declarations, all with standard axioms. See
  `checks/final-check-direct.log`.
- The fourth swarm worker was stopped: its contact+matching solver configurations
  had no complete refutation. Only its newly created unfinished traces were
  deleted; its sources and reports remain. The three accepted reports are not a
  cube-level solution.

## Open and not checked

- No full placement or cube has a completed DRAT refutation.
- The two centre spokes are not derived by the 139-clause S42 certificate.
- The 19 external exclusions were not independently replayed and the original
  39-family root coverage was not reconstructed. They are not asserted false.
- The separate T0 instantiation of every `S42.Inputs` field from the supplied
  physical case remains a transport premise, not a completed end-to-end bridge.
- The other cube-131 placements, cube 329, wider T0 boundary, seven-parent
  coverage and the unreturned-ticket branch remain outstanding.
- No arithmetic or counting claim is used to shorten the remaining search.

## Next useful input

Obtain the original 39-exclusion package and its root classification encoder, or
supply the separate colour-2 contact/cell-cut semantics that entail the S42
centre-edge conditions. More attempts on the two red-only formulas are excluded
by their checked models; more UNKNOWN solver time is not a substitute for
these inputs.
