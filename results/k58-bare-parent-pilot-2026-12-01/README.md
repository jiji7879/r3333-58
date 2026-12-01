# Bare-parent pilot: cases 1825 and 1828 closed (1 December 2026)

## Result

Two independently checked bare-parent formulas are UNSAT:

- `row.cnf + case_pins(1825)`;
- `row.cnf + case_pins(1828)`.

These are new exclusions of K58 row `00457a253b04` and raise the direct hard-parent count from 65 to
**67**. No capped formula, Theorem C, guard encoding, counter, symmetry or timeout inference was used
for either certificate.

| quantity | before the pilot | now |
|---|---:|---:|
| listed exclusions | 65,788 | **65,790** |
| effective cases remaining (94,528 minus exclusions) | 28,740 | **28,738** |
| open hard parents | 8,063 | **8,061** |

Both parents are shape 555, root profile $(15,14,14,14)$, $A_{17}=\{1,3,6,7,12\}$, and $k=4$:

| case | $C_{17}$ | $D_{17}$ | CNF SHA-256 prefix | solve time |
|---|---|---|---|---:|
| 1825 | $\{32,33,34,35,36\}$ | $\{44,49,50,51,52\}$ | `afc7c0068bf8` | 222.10 s |
| 1828 | $\{32,33,34,35,36\}$ | $\{47,49,50,51,52\}$ | `64104b973fb9` | 355.263 s |

**1149 was never run** because its assigned direction was reserved as a duplicate. It therefore does
not count as the third member of a two-out-of-three experiment and remains open. This pilot supports
trying longer caps on other bare parents, but supplies no closure rate for them and no broader row,
profile, cover, Lemma-L or Ramsey-bound conclusion.

## Independent certificates

| case | raw DRAT bytes | raw proof SHA-256 prefix | judge's independent replay |
|---|---:|---|---|
| 1825 | 675,820,669 | `c590adc07896` | `s VERIFIED`, 249.801 s |
| 1828 | 733,290,129 | `0ca1a80f18d3` | `s VERIFIED`, 366.451 s |

Both replays have 0 RAT lemmas in core:

- 1825: 8,376/169,386 core clauses; 2,477,214/5,327,938 lemmas; 245,034,185 resolution steps.
- 1828: 8,371/169,386 core clauses; 3,275,573/7,007,367 lemmas; 329,882,902 resolution steps.

The full outputs are `1825-drat.log` and `1828-drat.log`. Each raw proof also has a validated gzip
round trip:

| case | gzip bytes | gzip SHA-256 prefix |
|---|---:|---|
| 1825 | 329,928,949 | `9c06f5174adf` |
| 1828 | 369,566,088 | `fd51439b597b` |

The large proofs remain outside Git under `.ultramath/smx44pohy/m2/` and
`.ultramath/smx44pohy/m3/case1828/`.

## Reproduce

```sh
python3 results/k58-bare-parent-pilot-2026-12-01/verify.py
python3 results/k58-bare-parent-pilot-2026-12-01/verify.py --case 1825
python3 results/k58-bare-parent-pilot-2026-12-01/verify.py --case 1828
```

The default rebuilds both parent formulas, checks all CNF/proof/gzip hashes and both retained checker
logs, and reconstructs the exact two-case set delta. Supplying `--case` additionally replays that
case's full proof using a temporary decompression in `.scratch/`. `summary.json` has current counts
and immutable hashes; `new-cases.json` contains exactly 1825 and 1828.
