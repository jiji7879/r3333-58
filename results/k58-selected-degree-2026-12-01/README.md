# Selected-degree refinement of Lemma D

For a rainbow family of partners at $x$, with $Z_v=N_c(v)$ and outside union
$O=(\bigcup_dZ_{p_d})\setminus Z_x$, the new theorem proves

$$\sum_{d\in D}\deg_d(x)\le11|D|+|O|.$$

The disjoint refined parts $C_d=Z_{p_d}\cap N_d(x)$ make this union-sensitive;
coarse outside differences must not be summed in its place. Full-union and
aggregate-overlap forms are included at every order, with no natural-number
subtraction assumption.

For two active colours and the fourth colour $f$ at $K_{58}$,

$$35\le |Z_x|+\deg_f(x)+|O|.$$

This strengthens the original two-partner bound by exactly $16-\deg_f(x)$.
If $f$ is noncritical, the full union is at least 21, excluding two overlap-14
partners even at base 16. If both base and passive colours have degree at most
14, $|O|\ge7$ and outside union at most 6 is impossible. All seven weak root
profiles gain at least two over the old full lower bound $19$; the remaining
four gain up to seven.

These are structural restrictions on available rainbow constellations, not
proof that those constellations can be assembled globally and not Lemma L,
a parent exclusion, or a solver result. Abstract equality-set examples are
not colourings.

Nine declarations are integrated in `lean/K58/RefinedRainbow.lean` with only
`[propext, Classical.choice, Quot.sound]`. All 400,100 rainbow instances in the
supplied good $K_{40}$/$K_{41}$ models pass in outside, full-union and overlap
forms; all eleven profile tables pass. See [REPORT.md](REPORT.md) for the full
derivation and hypothesis audit.

```sh
bash results/k58-selected-degree-2026-12-01/work/verify.sh
bash lean/build.sh
```

No production row count or second-sender count is changed: 101,594/11,585 and
65,790/28,738/8,061 respectively.
