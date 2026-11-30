# Case 1634: a direct row-level exclusion (30 November 2026)

## Result

`row.cnf + the 47 unit literals of case 1634` is **UNSAT with a checked DRAT proof**. This is a new
exclusion of K58 row `00457a253b04`, and the **64th direct hard-parent closure** (18 earlier + 45
later + this case).

| quantity | before | now |
|---|---:|---:|
| listed exclusions | 65,786 | **65,787** |
| effective cases remaining (94,528 minus exclusions) | 28,742 | **28,741** |
| open hard parents | 8,065 | **8,064** |

Case 1634 is shape 555, $A_{17}=\{1,3,6,7,12\}$, $C_{17}=\{30,32,33,35,36\}$,
$D_{17}=\{45,49,50,51,52\}$, and $k=4$. It was one of the 199 shape-555/$k=4$ parents left open at
30 s in the earlier attempt table and is absent from the explicitly reconstructed previous
65,786-case union.

The acceptance uses **only the direct row proof**. It does not use UPDATE_5's capped-level $N+1$
certificate, a capped-to-row projection, the unresolved 10 colour-pivot or 291 support clauses,
placement completeness, catalogues, symmetry, orbit transport, relabelling or any timeout. **No
row/profile/cover/Lemma-L/Ramsey-bound conclusion follows.** The larger capped-level analysis is a
separate, now unnecessary, computational result.

## Independent verification

The judge rebuilt `row.cnf + K.case_pins(1634)` from the independent 125,248-case enumerator and
matched it byte-for-byte to both retained CNF copies:

```
p cnf 17847 169386
CNF SHA-256   e87fde003e2789ce356011f11cbf4478186d55b55543adf951d5824f5c746966
proof bytes   889123916
proof SHA-256 0fa945f56174af130caddb586fa34064d851ca0081231984bbacb35823a4d4bd
gzip SHA-256  70762a153e010e8413e5b811fd1bbef00c34ad8e0d5ab8c31bfd27f303b42feb
```

The gzip decompresses to exactly the raw proof above. A fresh run of the previously trusted
`drat-trim` binary (background job `jmx3jowis`) returned:

```
c 8430 of 169386 clauses in core
c 3533643 of 7638744 lemmas in core using 383804481 resolution steps
c 0 RAT lemmas in core
s VERIFIED
c verification time: 412.884 seconds
```

The full output is `independent-drat.log`. Formula/proof identity was checked again after the replay.
The raw proof and its gzip remain outside Git at:

```
.ultramath/smx3ie1g4/m2/work/run/row1634.drat
.ultramath/smx3ie1g4/m2/work/row1634_result/row1634.drat.gz
```

No large proof archive is committed.

## Reproduce

```sh
python3 results/k58-case1634-row-closure-2026-11-30/verify.py
python3 results/k58-case1634-row-closure-2026-11-30/verify.py --check-proof
```

The default rebuilds the case and checks all CNF/proof hashes plus the retained independent-check
record. `--check-proof` additionally reruns `drat-trim` on the full 889 MB proof (about seven minutes
on this VM); if the uncompressed copy is absent it decompresses the archived gzip into `.scratch/`.
`summary.json` carries the accepted totals and immutable hashes; `new-cases.json` contains only 1634.
