# Revisit A1: the exact two-arm level `L6` (withdrawn "dead" verdict)

Source: attachment `attachments/let-s-revisit-these-1jic/Review ... .txt`, item A1;
record `review/WALL_15141414_SWARM.md` §25 (withdrawn), §37, §47, §51;
package `results/two-arm-interface/README.md`; tooling `.ultramath/smwrmwgf7/m8/tools/`.

Goal statement (in the uniform fully-sending child of the `(15,14,14,14)` wall):
the two-arm instance `L6` = {words `Z`, independence `I`, pair rule `pair`/`pairuniq`,
exact coverage law `C1`+`C1sum` (`s_B+s_C in {9,10}`), per-slot caps `C2`,
six-point clauses `C3`, in-arm triangle-freeness `armT`, cross-arm triangle-freeness `crossT`}
at 14+14 slots, on each `K_15` template (`T^-` twisted=true, `U^-` twisted=false).

Decide `L6` (UNSAT with a DRAT proof replayed by drat-trim, or SAT with a witness that
passes the independent `model.check_two_arm`), or record precisely which sub-instances
remain open. Sub-results of value: the 9 arm-B pins left open at 45 s, run at a real
budget with proofs retained; the never-run `U^-` template (73 of the 381 rows).

Scope guard (from the record): closing the uniform child alone closes 0 ledger rows
unless paired with a `some_six` plan; a SAT model of `L6` is not a `K_58` colouring.
A timeout is never a verdict. Local search failure is not evidence of UNSAT.
