# A2 notes

1. Initial audit of `.ultramath/smwrmwgf7/m4/enc.py`: unlike m8's encoder, family (3)
   correctly imposes only `<=5` on a short arm, never the invalid `>=4`. Optional E4 is
   `sum_a coverage across both modelled arms >= k-5`, exactly the valid truncation bound.
   So A1's over-constraint does not invalidate this ladder's sampled UNSATs.
   Domain restriction is exact in source: `S` is precisely the words having an admissible
   pair colour against every pinned arm word; selectors only force the chosen word.
2. Rebuilt the T `(14,7)` CNF with the installed python-sat 1.9.dev22: byte-identical to
   the archived `.ultramath/smwrmwgf7/m4/cnf/A_T_14_7.cnf`, sha256
   `6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d`,
   `p cnf 8993 33597`.
3. The old report section 9 has two scope/count errors: it assigns automorphism orders
   32/160 to the K15 templates (those are K16; A1 independently confirmed K15 orders 2/10),
   and says closing both templates would close all 381 cases. A1's accepted reach analysis
   gives 7 uniform-child rows on T^-, 0 emitted rows on U^-, with some-six untouched.
4. Independent definition-only audit of all 12 witnesses in `.ultramath/smwrmwgf7/m4/wit/`:
   `work/audit_witnesses.py` accepts every one, 0 failures, on exact zero counts, ordinary-part
   independence, full-arm profiles, every pair colour and disjointness, every monochromatic
   triangle, E5 and E6 (`checks/witness-audit.log`). The first version of this new checker had
   the independence polarity reversed; it failed all 12 known-good controls, the polarity was
   corrected, and only then did the PASS above result. (Guard against a vacuous checker.)
5. The lexicographic block comparator was isolated from the CNF and tested by SAT on 240 random
   complete two-word cell assignments (equal, increasing, decreasing): 0 mismatches with direct
   Python tuple order (`checks/sort-audit.log`). Permuting slots in an arm is a symmetry of all
   families when the same domain applies to every free slot; sorting does not reorder pinned
   words in the sampled certificates.
6. Recomputed `S(B)` for the T and U `(14,6)` arm sets independently. Every one of the
   254,628/254,088 valid distinct words was rechecked, and the exact domain is
   13,463/14,685 respectively, multiset-equal to the stored list (`checks/domain-audit.log`).
   Rebuilt the two small full-domain certificates and repeated Kissat + strict drat-trim:
   T CNF `12b6a320…73f8bc1`, p cnf 103234 1447519, core 45,155, `s VERIFIED`, 0 RAT;
   U CNF `037fbf9c…704fb4`, p cnf 111788 1575829, core 58,429, `s VERIFIED`, 0 RAT.
   Proofs and hashes are in `checks/`. These refute all models whose 20 words agree with the
   verified k=6 witness and whose seventh short-arm word lies in S(B); by domain exactness
   that is all extensions of that arm/short-arm word set, still just one pinned cube each.
7. Swarm `smx4ztpw5` m1/d2 (deficiency-profile orbits), rechecked here:
   `aut.py` rerun gives Aut(T)=2 and Aut(U)=10 with cycle types as reported; `dpin.py calib`
   rerun gives SAT 12/12 when each witness's own words and profile are pinned.
   Independently from the stored generator permutations: every generator preserves all three
   template colours, each set of generators is closed under composition, direct canonicalisation
   of all 3,003 five-subsets gives exactly 1,527 T classes (51 fixed, 1,476 of size 2) and
   327 U classes (3 fixed, 48 of size 5, 276 of size 10), exactly the stored representatives.
   The split is complete by 4x+5(15-x)=70, hence x=5.
   Four U(14,7) pinned classes were measured UNKNOWN at 180-300 s, so no class closed. The
   known-SAT U(14,6) control is SAT in 22.7 s unsorted and UNKNOWN at 120 s sorted; this warns
   against transferring lex sort to free-arm instances. The report's 27 h U projection is only
   a naive 327x300 s pilot extrapolation, not a proof that no other class closes cheaply or
   that the full route is mathematically infeasible. The partition is exact; its use is undecided.
8. Swarm `smx4ztpw5` m2/d4 (relaxation lattice), independently checked:
   all seven reported Kissat models satisfy every clause of their own CNFs (0 falsified:
   R_T/R_U, S1T_T/S1T_U, S2T_T/S2T_U, RE_T). Literal subset inclusion holds for all six
   R/S1T/S2T subset instances on both templates. Repeating m4's independent pair-stage
   check on each decoded 21-word set gives exactly one failure each, `PAIR STAGE UNSAT`,
   so none of those relaxation models has the joint T+XT pair colouring. The member's
   third definition-only checker also passes all 12 k<=6 witnesses.
   Consequences accepted: dropping T alone leaves SAT; dropping XT alone leaves SAT;
   the fully degree/coverage-strengthened RE_T without T and XT remains SAT. Any rung
   refutation needs the joint pair-colour consistency, not profile or degree arithmetic.
   E1 is implied by family (2) and alpha=5, and E4 is vacuous at k=7 because the full
   14-arm already gives coverage >=4 > k-5=2. `RE_U` was not run, so the SAT statement
   about the extra-strengthened T-and-XT-free instance is recorded for T only.
   Direct sorted/extra CDCL runs on T and U remained UNKNOWN at cap; no verdict, and no
   new computational claim rests on them.
9. DECISION ON T: swarm `smx4ztpw5` m3/d3 found a full unpinned `(14,7)+XT` model on T.
   Independently verified at `checks/T14_7-sat-verification.log`:
   - CNF `rebuild_T_14_7.cnf` is byte-identical to the baseline, sha256
     `6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d`, `p cnf 8993 33597`;
   - raw model sha256 `82c2487ea42ae14f19defffc30d18ce9e0ef813454a328f64d76782320d5ab49`,
     8,993 assigned variables, **0 of 33,597 clauses falsified**;
   - the coordinator's independent definition-only audit of
     `wit/MODEL_Tminus_14_k7.json` (sha256 `65398cd6…3443c`) returns 0 failures: valid words,
     exact profile, every pair's root-colour ban and disjoint parts, no monochromatic triple,
     E5 and E6;
   - the original m4 checker re-solves a pair stage from scratch and returns 0 failures;
   - a direct additional check gives no E1/E2/E3 violations; E4 is vacuous by entry #8.
   The new arm's deficiency set is {0,10,12,13,14}, the same as sampled arm T_5 whose
   ordinary words did not complete, directly demonstrating that the profile is not the
   obstruction. CONSEQUENCE: `(14,7)+XT` is SAT on T; no UNSAT cover of T's arm space can
   exist at any depth, and the two-arm UNSAT route is closed negatively on T. Every model
   restricts by deleting short-arm slots, so the same arm also provides k<=6 models.
   This is not a K58 colouring and not SAT of the uniform three-arm/42-slot branch: it uses
   only B and a seven-subset of C, with D and C\C' projected out. U remains undecided.
10. Final unaccepted `smx4ztpw5` m4 report is superseded on T by #9: its "no model found /
    rung undecided on both" text was finalised without incorporating m3's simultaneous witness.
    It must not be used to direct further search. Its warning about lex sort is narrower than
    the wording: sort is unsound when unequal per-slot domains make slot permutations
    non-automorphisms; same-domain `restrict` and the accepted sort_blocks usages are not
    invalidated by that observation.
11. Independently checked the m4 proposal E7 by hand and on all accepted models. For c in C'
    and f in {0,2,3}, at most five b in B may have cross colour f; for b in B and f in
    {0,1,3}, at most five c in C'. On such a cross-f set, each same-arm edge has only two
    remaining colours, so R(3,3)=6 bounds its size by five. The verified T k=7 model has no
    E7 violation and maximum exactly 5; all 12 earlier witnesses also pass. This is a sound
    optional strengthening, not a refutation of that witness.
12. SCOPE CORRECTION to the natural over-reading of m3's headline: SAT at (14,7) kills an
    UNSAT at that rung only; monotonicity (SAT at k implies SAT at every smaller k) does not
    imply SAT at higher k. The next open targets are T at k=8 and U at k=7, now being run in
    `smx51xxba`. An UNSAT at a higher rung would still close the corresponding projection.
