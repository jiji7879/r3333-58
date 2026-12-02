# Independent computations

Expected dimensions and signs were fixed in the script docstrings before the final successful
run (earlier model, projection and sign errors were rejected, not used as outputs).

| Item | Expected | Observed | Status |
|---|---|---|---|
| Heisenberg CE over Q | dims `(1,3,3,1)`, ranks `(0,1,0)`, Betti `(1,2,2,1)` | same | agree, complete for this example |
| Heisenberg CE over F2, F3 | same ranks/Betti for direct signs-as-elements controls | same | agree for the declared controls, not arbitrary-char cyclic homology |
| Bracket properties | skew symmetry, Jacobi, central z, nonzero `[x,y]=z` | true in all three fields | agree, finite model scope |
| GK one-dimensional CA/CC from §6.10 | `(0,1,0)`, `(1,0,0)` for degrees 0,1,2 | same | agree for this example, using the source complex formulas |
| Cyclic-operad vs generalized Connes equality | no explicit complex or common coefficient category supplied | not computed | **not reproducible** |

The scripts `repro/check_heisenberg_ce.py` and `repro/check_gk_one_dimensional.py` are the
coordinator's independent computations. Outputs `.txt` and `.json` record exact expected and
observed values. They assume no third-party mathematical theorem for the Heisenberg part. GK's
chain formula is a cited source hypothesis for the second comparison, not a new derivation of the
whole theory.
