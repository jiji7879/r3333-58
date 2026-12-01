# Case 1166: direct row-level exclusion (1 December 2026)

## Result

`row.cnf + the 47 unit literals of case 1166` is **UNSAT with an independently verified DRAT proof**.
This is a new exclusion of K58 row `00457a253b04` and the **65th direct hard-parent closure**.

| quantity | before | now |
|---|---:|---:|
| listed exclusions | 65,787 | **65,788** |
| effective cases remaining (94,528 minus exclusions) | 28,741 | **28,740** |
| open hard parents | 8,064 | **8,063** |

Case 1166 is absent from the explicitly reconstructed previous union. It is shape 555,
$A_{17}=\{1,3,6,7,12\}$, $C_{17}=\{33,35,36,37,38\}$, $D_{17}=\{46,48,49,50,51\}$.

**The bare-parent proof is the entire certificate.** It uses no capped formula, no capped-to-row
projection, no Theorem C, no counter encoding and no timeout. No row/profile/cover/Lemma-L or
Ramsey-bound conclusion follows.

## Independent verification

The judge independently rebuilt `row.cnf + K.case_pins(1166)` and matched the formula after
normalising DIMACS comments:

```
p cnf 17847 169386
CNF SHA-256       19b43d6c715832c9f5b1c60ecaf5fe094c1c6ee0ef1f13229ecd4c8b65bde3cb
proof bytes       244014380
proof SHA-256     0e2407879f783fc7f84e4058547b865cc4d16470b5f39fe94f5180a7f94bdf8c
gzip SHA-256      2b341885850327a0181df1366b66c1eb1ce36a324049ca012c0a1b461cf31dd7
```

The gzip decompresses to the exact binary proof above. A fresh trusted `drat-trim` replay returned:

```
c 9728 of 169386 clauses in core
c 1073385 of 2679524 lemmas in core using 88657177 resolution steps
c 0 RAT lemmas in core
s VERIFIED
c verification time: 77.722 seconds
```

See `base-drat.log`. The compressed proof remains outside Git at
`.ultramath/smx40e671/m3/base_pins_binary.drat.gz` (120,437,336 bytes).

## Independent Theorem-C guard corroboration

The three at-most-14 overlap guards for $x=18,19,20$ were also solved and replayed independently.
For each $z\in Z=N_1(17)$, the respective formula contains the 15-literal clause
$\bigvee_{y\in Z\setminus\{z\}}\neg\operatorname{col}(x,y,1)$. All 16 clauses together assert
overlap at most 14, without fresh variables. Exhaustive evaluation of all $2^{16}$ assignments
confirms that semantic identity independently of any counter encoding.

| guard | CNF SHA-256 prefix | DRAT bytes | independent verdict |
|---|---|---:|---|
| $x=18$ | `df7109caea4a` | 689,303,321 | `s VERIFIED` in 109.770 s |
| $x=19$ | `693cf95fece4` | 689,038,621 | `s VERIFIED` in 103.299 s |
| $x=20$ | `fcb136cc9ecd` | 574,781,474 | `s VERIFIED` in 83.289 s |

All three have 0 RAT lemmas in core; their logs are `x18-drat.log`, `x19-drat.log` and
`x20-drat.log`. With all three, at least 15 of the 16 entries of $Z$ lie in each $N_1(x)$, so the
accepted `K58.theoremC` independently contradicts a parent model. This alternate route is
corroboration, not a second exclusion and not an assumption needed by the bare-parent certificate.
Case 1092 remains part of the old ledger and is never counted again.

## Reproduce

```sh
python3 results/k58-case1166-row-closure-2026-12-01/verify.py
python3 results/k58-case1166-row-closure-2026-12-01/verify.py --check-proof
```

The default rebuilds the parent and all three guard formulas and checks every CNF/proof/gzip hash
and the four retained independent verdict logs. `--check-proof` additionally reruns `drat-trim` on
the bare-parent proof (about 80 s here), using a temporary decompression in `.scratch/`.
`summary.json` carries exact counts and hashes; `new-cases.json` contains only 1166.
