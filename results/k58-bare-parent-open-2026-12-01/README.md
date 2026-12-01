# Follow-up bare-parent batch: three controlled OPEN outcomes (1 December 2026)

The follow-up pilot to the accepted closures of 1825 and 1828 produced **no new exclusion**. Cases
1149, 1529 and 1553 each had one CaDiCaL 2.1.2 run at exactly 600 s on `row.cnf + 47 case units`.
All three runs used the cap and returned no `s` verdict line. They are **OPEN**, not near-misses and
not evidence of SAT or UNSAT.

| case | CNF SHA-256 | run record | trace control |
|---|---|---|---|
| 1149 | `b521d40df62c80ed6437892b27ef763f8dd66ec4851dc408c27f387263a5ee17` | 600.00 s real, exit 0, no verdict | `s NOT VERIFIED`, `c ERROR: no conflict` |
| 1529 | `cfd0f5740a17994b17b2a11cb486f262b44c1e517726e768c1b389872a38871a` | 600.00 s real, exit 0, no verdict | capped/incomplete trace; no replay proposed |
| 1553 | `faac1b7ff2a7d4b3fa87d9e7701b6517c4a4e3fea6e53ae14364f9a05f38721d` | 600.00 s real (600.014 wall measured), exit 0, no verdict | `s NOT VERIFIED`, `c ERROR: no conflict` |

The certified state remains **65,790 exclusions / 28,738 effective cases / 8,061 open hard parents**.
Only the separate accepted additions of 1634, 1166, 1825 and 1828 are included in those numbers.
No future cap, guard, capped formula or Theorem-C inference is licensed by these results, and no
row/profile/cover/Lemma-L/Ramsey claim follows.

`verify.py` rebuilds all three formulas, checks their source hashes and timeout logs, validates the
partial-trace `NOT VERIFIED` controls where present, and confirms all three cases remain absent from
the current union. `summary.json` records every case-level outcome and source hash. No large truncated
trace was committed; only solver and control logs are retained here.
