# PASS — finite cases

The coordinator reran both reproduction scripts. Expected values occur in their docstrings and
in `reproduction.md` before the observed JSON.

* `check_heisenberg_ce.py` → ranks `(0,1,0)`, Betti `(1,2,2,1)` for Q,F2,F3; `d^2=0`; Jacobi,
  skew-symmetry, centric z, repeated-argument and `dz*(x,y)=-1` checks all pass.
* `check_gk_one_dimensional.py` → `CA=(0,1,0)` and `CC=(1,0,0)`, degrees 0,1,2, all wedge ranks
  and nullspace dimensions independently enumerated.

This covers the declared finite examples and no generality beyond them. It is **not evidence of
C4 or C5**.
