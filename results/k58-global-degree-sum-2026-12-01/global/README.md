# Global degree and intersection sums from Lemma D

Ten declarations prove nontruncating degree-sum and intersection consequences
of Lemma D. For $Z_v=N_c(v)$ and a non-$c$ edge $xp$, the general form is

$$|Z_x\cap Z_p|+n\le44+\deg_c(x)+\deg_c(p).$$

At order 58 this is $|Z_x\cap Z_p|+14\le\deg_c(x)+\deg_c(p)$. Degree sum 14
forces disjoint neighbourhoods and union cardinality 14. Let
$S=\{p\ne x:\operatorname{col}(x,p)\ne c\}$. At $K_{58}$, $|S|+\deg_c(x)=57$, and

$$\sum_{p\in S}|Z_x\cap Z_p|+14|S|\le |S|\deg_c(x)+\sum_{p\in S}\deg_c(p).$$

The full non-$c$ neighbour aggregation is kernel-checked. The independent
finite script separately checks 400,100 rainbow families and 4,800 pair instances
in good $K_{40}$/$K_{41}$ colourings, not every global sum. Every new declaration
uses only `[propext, Classical.choice, Quot.sound]`, with no `sorry`,
`native_decide` or new axiom.

The integrated source is `lean/K58/GlobalDegreeSum.lean`.
[REPORT.md](REPORT.md) is the original direction report retained for its full
mathematical derivation and pre-integration scope statements. Run:

```sh
bash results/k58-global-degree-sum-2026-12-01/global/verify.sh
bash lean/build.sh
```

No solver, parent exclusion, Lemma-L proof or $K_{58}$ sharpness model is
claimed. Both production ledgers are unchanged.
