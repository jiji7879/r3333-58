# Exact $F_{18}/F_{19}$ audit for parents 1166, 1825 and 1828

## Outcome

All six formulas asserting **at most 14** colour-1 neighbours in the fixed
16-point set $Z_{17}=N_1(17)$ are UNSAT with fresh `drat-trim` replays:

- parent **1166**, $x=18,19$;
- parent **1825**, $x=18,19$;
- parent **1828**, $x=18,19$.

Every formula is the original `row.cnf`, exactly that parent's 47 unit pins,
and exactly 16 overlap clauses (169,402 clauses total). No capped formula,
near-copy map, auxiliary counter, timeout inference, $F_{20}$, or Theorem C is
used in these checks. **There are no new parent exclusions and no ledger
changes.** The existing direct bare-parent certificates for all three parents
stand independently.

## 1. Guard encoding and exhaustive semantic check

For $x\in\{18,19\}$ and each $z\in Z_{17}$, append

$$\bigvee_{y\in Z_{17}\setminus\{z\}}\neg\operatorname{col}(x,y,1).$$

The 16 clauses together hold exactly when the overlap is at most 14. The
builder evaluated all $2^{16}$ Boolean overlap assignments for each parent's
actual ordered $Z_{17}$, and separately checked every boundary 15-subset and
the full 16-set against the DIMACS clauses. Per parent, 65,519 assignments
satisfy the guard (sizes 0 through 14), and exactly 17 falsify it (the sixteen
15-subsets and the full 16-set). This is 196,608 exhaustive assignments over
the three parents, all passing.

The three fixed sets are:

| parent | $Z_{17}$ |
|---|---|
| 1166 | `{0,1,3,6,7,12,33,35,36,37,38,46,48,49,50,51}` |
| 1825 | `{0,1,3,6,7,12,32,33,34,35,36,44,49,50,51,52}` |
| 1828 | `{0,1,3,6,7,12,32,33,34,35,36,47,49,50,51,52}` |

The builder independently checks all 43 case indicators at vertex 17 (the
other colour-1 edges are row/template fixed), the exact case tuples, the
47-unit parent construction, all guard literals, and the three root triangle
clauses making 17, 18 and 19 pairwise non-colour-1 joined.

## 2. Fresh certificate results

`verification` is the time printed by `drat-trim`; the driver wall time also
includes gzip decompression and hashing. Every run returned code 0,
`s VERIFIED`, and `0 RAT lemmas in core`.

| parent | target | CNF SHA-256 | core clauses | resolution steps | verification |
|---|---:|---|---:|---:|---:|
| 1166 | $F_{18}$ | `df7109caea4a48e2b652c278212ce61db8b77b05316426c48bb40bbc9c60ea3c` | 9,743 | 111,106,456 | 105.838 s |
| 1166 | $F_{19}$ | `693cf95fece46f88e1ed390105d433ed7cace5d66af222b956b778fc4e0b6fd2` | 9,748 | 108,397,486 | 104.032 s |
| 1825 | $F_{18}$ | `4d82bf5834a5735d0fb156daaf0441c6292aaba46976a71817c5bb20679c2fff` | 8,376 | 245,034,185 | 241.272 s |
| 1825 | $F_{19}$ | `7b34ef1dda9a217fdab1d689eb04d95444a52a7e1192a51e52bec1b03e51f4d9` | 8,376 | 245,034,185 | 237.091 s |
| 1828 | $F_{18}$ | `3cccc4aee55fd6de8a219e48e3a674a991c5bfc15d6c40ec335940799deba245` | 8,371 | 329,882,902 | 381.760 s |
| 1828 | $F_{19}$ | `c21d7ca5a55ff28c6d3a9b15b4480753a802d615a80cd1b7e001e6ddf46f96e6` | 8,371 | 329,882,902 | 398.860 s |

The two rebuilt 1166 formulas match the previously published CNF hashes
byte-for-byte and use the existing 1166 guard DRATs. Their raw proof hashes
were rechecked as `98c2266d…10df` ($F_{18}$) and `fe6d94ee…bd74`
($F_{19}$).

For 1825 and 1828, no new solving was necessary: the already accepted direct
**bare-parent** DRAT was replayed unchanged against each formula obtained by
appending the 16 guard clauses. The exact raw proof hashes are respectively
`c590adc07896f382778a8d872035e26378c6a86c57c1308b82617b7a289da3c2` and
`0ca1a80f18d3a91cbd58fc94f7756f6a95b8328cdf036247be5ef7584de53b9b`.
Thus these four guard verdicts are logical corollaries of the direct
bare-parent refutations, not independent evidence for a $D$-based closure.

## 3. Why only $F_{18}$ and $F_{19}$ are needed

This paragraph is conditional on the new $D_2$/triple corollary; it does not
assume that corollary as part of the CNF checks. Suppose a model of one bare
parent exists. UNSAT of its two guard formulas forces

$$|Z_{18}\cap Z_{17}|\ge15,\qquad |Z_{19}\cap Z_{17}|\ge15.$$

Here $|Z_{17}|=16$, and the usual three-colour neighbourhood bound gives
$|Z_{18}|,|Z_{19}|\le16$. Consequently each of $Z_{18}$ and $Z_{19}$ has at
most one point outside $Z_{17}$, so

$$|Z_{17}\cup Z_{18}\cup Z_{19}|\le16+1+1=18.$$

Vertices 17, 18 and 19 are pairwise non-colour-1 joined: each is colour-1
joined to the root, and a colour-1 edge between any two would close a
monochromatic triangle. The triple corollary therefore selects one of the
three vertices from which the other two are seen in distinct non-colour-1
colours. Applying $D_2$ there gives

$$|Z_{17}\cup Z_{18}\cup Z_{19}|\ge58-49+5\cdot2=19,$$

a contradiction. In particular, the argument does **not** need the partners'
colours at vertex 17 themselves to differ: the triple corollary may select 18
or 19 instead. It needs no lower bound on $|Z_{18}|$ or $|Z_{19}|$, no third
partner, no $F_{20}$, and no Theorem C.

This is only a conditional alternate route. None of these parents was closed
by this report: their separate direct bare-parent proofs remain the actual
exclusions. The frozen states remain **101,594 CERTIFIED / 11,585 OPEN**
globally and **65,790 exclusions / 28,738 effective open cases / 8,061 open
hard parents** for the second-sender state.

## 4. Reproduce exactly

From the repository root:

```sh
python3 results/k58-lemma-d-instances-2026-12-01/verify_guards.py --build

python3 results/k58-lemma-d-instances-2026-12-01/verify_guards.py --replay 1166 18
python3 results/k58-lemma-d-instances-2026-12-01/verify_guards.py --replay 1166 19
python3 results/k58-lemma-d-instances-2026-12-01/verify_guards.py --replay 1825 18
python3 results/k58-lemma-d-instances-2026-12-01/verify_guards.py --replay 1825 19
python3 results/k58-lemma-d-instances-2026-12-01/verify_guards.py --replay 1828 18
python3 results/k58-lemma-d-instances-2026-12-01/verify_guards.py --replay 1828 19

python3 results/k58-lemma-d-instances-2026-12-01/verify_results.py
```

`--build` performs the exhaustive checks and rebuilds all six CNFs. Each
`--replay` verifies the source gzip hash, streams the raw proof into this
member's `work/` directory, verifies raw size and SHA-256, runs the retained
trusted `drat-trim` binary with `-t 1800`, records the complete output, and
deletes the temporary raw proof. `verify_results.py` checks all six retained
receipts against the CNF hashes and emits `summary.json`; it is a receipt
check, not a substitute for the replay commands above.

Artifacts:

- `verify_guards.py`: builder, independent finite checks and replay driver;
- `manifest.json`: formulas, parent tuples, fixed sets and expected hashes;
- `build.log`: successful build and exhaustive-check output;
- `out/`: three bare-parent CNFs and six guard CNFs;
- `logs/case*-drat.log`: complete fresh checker outputs and identities;
- `replay-*-driver.log`: console receipts for the six replay commands;
- `verify_results.py`, `verify-results.log`, `summary.json`: final receipt audit.
