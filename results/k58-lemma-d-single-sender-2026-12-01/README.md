# Single-sender residual and tightness from Lemma D

For distinct $x,p$, let $d=\operatorname{col}(x,p)\ne c$, $Z_v=N_c(v)$, and put
$C=N_d(x)\cap Z_p$, $O=Z_p\setminus Z_x$, $R=O\setminus N_d(x)$,
$I=Z_p\cap Z_x$. Seven new Lean declarations prove

$$\deg_d(x)+|I|+|R|\le11+|Z_p|\le27.$$

The proof uses the exact disjoint decomposition $O=C\sqcup R$, the refined
endpoint bound $\deg_d(x)\le11+|C|$, and $|O|+|I|=|Z_p|$. Thus outside points
in a wrong central colour consume the same slack as common neighbours.

At central degree at least 15, overlap plus residual is at most 12; at degree
16, at most 11. At coarse tightness $\deg_d(x)+|I|=11+|Z_p|$, $R$ is empty and
$O=C$. At the numerical boundary $\deg_d(x)+|I|=27$, the partner has degree 16
and again $O=C$.

`lean/K58/LemmaDSingleSender.lean` is the integrated module; it imports D, not
Theorem C. All seven declarations use only
`[propext, Classical.choice, Quot.sound]`, with no `sorry`, `native_decide`, or
new axiom. The complete independent proof discussion is in [proof.md](proof.md).

From the repository root:

```sh
bash results/k58-lemma-d-single-sender-2026-12-01/verify.sh
bash lean/build.sh
```

The Python replay independently checks all 9,600 eligible ordered endpoint
instances in the good $K_{40}/K_{41}$ models, including 9,292 positive-residual
and 43 tight cases. These tests confirm the statements are nonvacuous but are
not a substitute for proof. No CNF, solver or parent closure is claimed.
The frozen cover and second-sender counters stay unchanged: 101,594/11,585 and
65,790/28,738/8,061 respectively.
