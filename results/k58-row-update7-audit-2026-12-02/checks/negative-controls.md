# Verification notes and negative controls

Native expanded verifier: **PASS**, 80.366 s. It did not run a near/far solve and did not reread the large far proof. Two completed older full proof replays remain the proof evidence (441.322 s and 433.927 s), not a claim that the package's default check replayed them again.

The full CNF identity, counter semantics, full-row vertex symmetry, catalogue gadget, complete palette-residual ledger, 24 conditional gadget transfers, near record arithmetic, six-parent reference geometry and 16 Lean axiom reports all completed. The verdict remains parent 1500 OPEN and no global/Ramsey advancement. Pass output is `checks/native.log`.

Relocation harnesses replacing the members' depth-assuming wrappers were corrected without editing mathematical bodies. A self-hash failure caused by logging into a checksummed file was fixed by keeping run logs out of the source hash set. The final expanded pass is the claimed verification result, not these preliminary path/packaging errors.

## Deliberately corrupted artifacts

1. In a separate fresh checkout, `install_inputs.py` installed eleven untracked inputs. Re-running it accepted all eleven as byte-identical. The final byte of the separate frozen-row copy was then actually changed and its new SHA-256 verified different. A further install attempt **refused to overwrite the mismatched input**, as required; the archived exact row was restored and measured again as `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`.
2. The completed far checker log was copied and its single `s VERIFIED` marker was actually replaced with `s UNKNOWN`. `verify_artifacts.py` rejected this altered replay receipt with an assertion naming it. The unchanged two original checker logs were not modified.
3. The conditional palette work has its own negative controls: non-symmetric toy catalogue rejection, 109,200 naïve clause-map mismatches and 70 false target clauses under the naïve valuation, a deliberately wrong host edge, plus the identity palette positive control. All 24 conditional gadget replays use the full 180,315 added clauses, and all five nonidentity root-colour actions produce explicit incompatible host-only cores.

The separate clean checkout was constructed by `git archive HEAD` followed by extraction of the tested archive. Its existing catalogue cache was linked read-only; no toolchain was installed or fetched. The initial full Lean build reached the five-minute foreground ceiling during `K58/Multiplicity`. The supported background resume job `jmx5pjdsc` continued through all modules and finished with **exit code 0**, including `K58/Check.olean`; the raw logs contain no `error:`, `sorryAx` or `native_decide` declarations. All printed axiom lists contain only `propext`, `Classical.choice`, `Quot.sound` (or no axioms), with standard linter/deprecation warnings separate from proof status.

The final relocated verifier against that exact extracted package then passed in **75.076 s**: `checks/fresh.log`. All eleven external inputs were accepted as identical on installation for that checkout. Formula-generation, counter, vertex-symmetry, arithmetic, complete palette-residual, conditional-gadget, root-obstruction and all 16 focused Lean axiom checks pass. The full archive's internal manifest and CRC pass as well. Verification writes rebuilt artifacts only under the checkout's `.scratch/`.

These are fail-closed verifications only. They are not new SAT/UNSAT closures, and neither the optional full far replay nor the requested ten-hour near run was performed by this packaging check. The far proof's two completed original full-byte RUP replays remain the certificate evidence; no partial near DRAT has been retained or promoted.
