# Recomputation record

Project Python (3.12) ran `verify.py`, `test_pair.py`, `controls.py` and
`supports.py` without errors; their outputs are retained with those names.

Independently ran `verify_six.py` from the separate audit: complete enlarged
banks 260/204/450/527/1011/530, original filtered banks 119/160/276/380/692/384,
all explicit 17-set union tests positive, maximal support size 13 at each nonvacuous
boundary, and val=16 for both clean exteriors. Exit 0; ALL CHECKS PASS.

Using the pinned `.scratch/k58/.venv` Python with Cadical153, every ideal clause
in every cell was tested by `verify_cells.py`: 1,456 clauses/cell x 3 cells x
{full, reduced} = 8,736 logical consistency checks. All negated target clauses
were UNSAT, so none of the ideal cell requirements was weakened by shorthand or
pinned forms. `checks/cell-ideal-verification.{json,log}` record this.

A fresh compound file was modified to allocate its 53,508 counters above the
K14 base rather than the reduced base offsets. `verify_combined.py` reproduces
its entire 627,811 clauses independently and checks byte-identical output and a
modified-variable mismatch. It returns PASS. CaDiCaL 2.1.2 on that exact hash
returned UNKNOWN at 1,200s / 9,769,970 conflicts. The 1.6GB unfinished trace
was hashed in `checks/combined-solver.json` and deleted.
