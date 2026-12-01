# m2 results — ladder structure, orbit soundness, template transfer

All numbers below were produced in this VM by me, from my own rebuild of the
instances (my copy of `enc.py`/`check.py`, run from this directory). Nothing
here is quoted from another member without an independent check.

## 1. Pipeline calibration

`enc.build('k15_template_Tminus_aut2_m4.col',[14,7],xt=True,extra=False)` in my
copy reproduces the coordinator's baseline CNF exactly:

    p cnf 8993 33597
    sha256 6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d

Identical to `cnf/rebuild_T_14_7.cnf` in `.ultramath/smx4ztpw5/m3/`. My copy of
`enc.build(T,[14,8],...)` also reproduces m3's `plain_T_14_8.cnf`:

    p cnf 9770 36860
    sha256 07faa31dc347e3b167f8ee4e5a2543df6260afa5ffd5e8988653a9084f216977

So three independent builds (m3, coordinator, me) agree on both instances.

## 2. Heredity / initial-segment theorem, machine-checked at definition level

Claim: for a fixed template, `SAT(14,k)+XT => SAT(14,k-1)+XT`. Every family in
the encoder refers to the second arm only through "the set of its slots"
(coverage per arm, pairs of slots, triangles inside the arm, cross triangles),
so deleting one short-arm slot leaves an object of the same kind with one fewer
short word. Checked, not just argued: I took the 21 words of the VERIFIED
T(14,7) witness, dropped the last short word, and ran the definition-level
checker at sizes `14,6`:

    check.py k15_template_Tminus_aut2_m4.col 14,6 wit/T_14_6_drop_last.model
    -> failures: 0, ALL FAMILIES HOLD (pair stage re-solved from scratch)

Consequences: the set of admissible k is an initial segment of the integers, so
(a) SAT at k proves SAT at every lower rung, and (b) UNSAT at any k closes every
higher rung. Verified data: SAT holds at every k <= 7 on T and every k <= 6 on U;
T at k=7 is the frontier.

## 3. Orbit lemma — arm-internal lex-leader is sound, and validated

Permuting the slots *inside* one arm is an automorphism of every family of the
encoder (cells, exactly-five-zeros, per-arm coverage, pair rule, T, XT, E5, E6
are all slot-symmetric inside an arm; only the *set* of slots of an arm is ever
used). Hence for any model there is a model whose words inside each arm are
lexicographically non-decreasing, and imposing that costs no model class.

Validated empirically on the verified object rather than assumed: I sorted the
14 B words and the 7 C' words of the T(14,7) witness and re-checked from the
definition:

    check.py k15_template_Tminus_aut2_m4.col 14,7 wit/T_14_7_sorted_words.model
    -> failures: 0, ALL FAMILIES HOLD (pair stage re-solved from scratch)

So the orbit restriction is non-empty at k=7 on T: it is available as a sound
speedup for the frontier rung (it is NOT combined with any pin, which would
break the symmetry).

## 4. Above-frontier probes (T(14,9)+XT) — UNKNOWN, never UNSAT

| instance | p-line | sha256 | run | verdict |
|---|---|---|---|---|
| plain T(14,9) | `p cnf 10475 40193` | `3d4030dc5832795298b44d75ef9f127d9d0cd6718fd7b542d47db86def49951a` | cadical -t 600 | UNKNOWN (600 s wall, 393 s CPU, contention) |
| orbit-restricted (both arms lex-leader, `sort_blocks=[(0,14),(14,23)]`) | `p cnf 10790 45527` | `111d299334e809087ccfdf468fa8c4e8015f0136ec5022f0c13d1459930f9af1` | cadical -t 610 | UNKNOWN at 3,086,162 conflicts (610 s wall, 231 s CPU) |

Both are `enc.build(T,[14,9],xt=True,extra=False)` (plus the sort for the second).
A timeout is not a verdict: **no claim is made about (14,9)**.

Why this matters for planning: only a POSITIVE k=9 answer would inform the
frontier, because SAT(9) => SAT(8) but UNSAT(9) says nothing about k=8. Two
capped runs returning UNKNOWN therefore justify dropping the above-frontier
route rather than extending it.

## 5. Template transfer: none — the two rungs are logically independent

Question: is a valid object on T also valid on U (and conversely)? If it were, a
T(14,8) model would give a U(14,8) object, hence U(14,7) SAT by heredity, and
target (2) would follow from target (1). It does not:

| object | k | under T | under U |
|---|---|---|---|
| T witness 1..6, and T(14,7) verified | 1..7 | pass | **FAIL** |
| U witness 1..6 | 1..6 | **FAIL** | pass |

All 13 objects were re-checked from their word lists at their own sizes under
both templates. The failures are all in family **W2** (`M_f(x)` f-independent in
the template) — the only template-dependent family; the cell/coverage/pair/T/XT
families are template-independent and pass throughout.

Consequence: targets (1) T(14,8) and (2) U(14,7) are genuinely separate
problems; neither result transfers to the other. Any k=8 model must be built on
its own template.

## Files

- `vfy.py` — clause-level validator + slot-permutation (orbit) utility.
- `wit/T_14_7_sorted_words.model` — the verified k=7 words, both arms sorted.
- `wit/T_14_6_drop_last.model` — same object minus one short word (heredity).
- `wit/x/*.model` — the 13 witness word lists as DIMACS `v`-lines (c-vars only).
- `cnf/T_14_9.cnf`, `cnf/T_14_9_sb.cnf` — the two above-frontier probes.
- `log/T_14_9.out`, `log/T_14_9_sb.out` — full solver logs.
- `cnf/T_14_7_rebuild.cnf`, `cnf/T_14_8.cnf` — calibration builds (hashes above).
