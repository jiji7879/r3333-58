# Enumeration-free certification of the second-sender case family, and exact exhaustion of donor-core reuse

Member m1, swarm smx51s2by. Everything below was recomputed in this working
directory (`.ultramath/smx51s2by/m1/`); no repository file was modified.

## 1. Objects and identities

* Frozen row: `research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf`,
  SHA-256 `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`,
  17,847 variables, 169,339 clauses. The hash assertion is the same one
  `results/k58-six-parent-exclusions-2026-12-01/certify_transport.py` makes.
* Case family: `K.case_list(row)` from
  `results/k58-pin-node-closures-2026-11-30/code/k58m7.py` gives **125,248**
  cases; case `i` has a 47-literal pin set `K.case_pins(cases[i])` = 4 sender
  guards (`11598 12076 12554 13032`) plus, for each of the 43 outside vertices
  `y`, the signed indicator `±var(17,y,1)` (+ iff `y` is in the case support).
  Every listed case pins **all 43 indicators, in one polarity or the other**.
  Rebuilding the six admitted targets from this data reproduces their recorded
  SHA-256 exactly (`out/targets-rebuild.json` equivalent check inside
  `code/scan_cores.py`: all six match `certification-records.jsonl`).
* Accepted union (65,796) used for every dedup below:
  `rup58754 ∪ ac40425 ∪ direct18 ∪ bare-core-222 ∪ new-cases(3,168) ∪
  k58-new-hard-parents/new-cases(45) ∪ {13319,63495,1634,1166,1825,1828} ∪
  {1044,1047,1189,1198,1281,1285}`. The assertion `len == 65796` is checked in
  `code/scan_cores.py` and `code/partition.py`.

## 2. Tool: `code/rupcheck.c`

A from-scratch C verifier with two modes.

* `rupcheck CNF PROOF` — exact, addition-only RUP verifier. Semantics are
  deliberately identical to `drat-trim CNF PROOF -p -U`: deletion records are
  ignored (database only grows), every added clause must be RUP (no RAT is ever
  attempted), and the proof must contain the empty clause. Watched literals,
  level-0 trail, no search.
* `rupcheck --upscreen BASE.cnf CASES.txt OUT.txt` — loads the base formula
  once, propagates its unit closure, then for each listed case asserts its pins,
  propagates, and reports conflict/no-conflict with no search at all.

**Scope of validation, stated exactly.** The `--upscreen` mode is validated
end-to-end (64/64 agreement with drat-trim, §3). The whole-proof mode is *not*
release-quality: it verifies certificates 1044 and 1047 in forward order, but it
**falsely rejects** 1189 (at addition 14,788), 1198 (at 20,760), 1281 (at 14,345)
and 1285 (at 14,728) (`out/rupcheck-six.json`). That this is *my* bug and not a
property of the certificates was settled with drat-trim as an independent
oracle: take the exact target CNF plus the first 20,759 additions of case 1198's
proof, add the twelve unit clauses that negate addition 20,760, and hand
drat-trim the one-line proof `0` — it prints `s VERIFIED`, so addition 20,760 is
RUP w.r.t. that forward database (`work/o.cnf` recipe in §7). My forward
propagation therefore loses something on long proofs (a stale-watch/
assumption-state defect; `stale_drops` is 0 and the trail reaches 2,080
assignments, so the failure is in the assumption path, not detected corruption).
The tool never reports a false VERIFIED on the objects tested, but it must not be
used as an admission checker until fixed: use drat-trim for that, and use
`rupcheck` only for the screen and as a cross-check that agrees.

## 3. Result A (positive, measured): the propagation partition is exact and cheap

`rupcheck --upscreen row.cnf work/case-pins.txt work/up-all.txt`

```
c cases=125248 propagation_conflicts=58754
wall 1.47 s, maxrss 13,436 kB
```

**Exactly 58,754 of the 125,248 listed cases are refuted by unit propagation
alone, and that set is set-equal to `rup58754.json`:**

```
propagation_equals_rup_ledger      : true
propagation_minus_rup_ledger       : []
rup_ledger_minus_propagation       : []
propagation_inside_union           : true   (propagation minus union = [])
union_minus_propagation            : 7042
six_new_cases_are_non_UP           : []     (all six are non-UP)
```

Consequences.

1. The largest single component of the union (58,754 of 65,796 = 89.3%) is now
   **re-derivable from scratch in 1.47 s** by a deterministic tool, instead of
   resting on a historical solver ledger. A re-audit does not need any retained
   proof bytes for it.
2. Every one of those 58,754 cases can be admitted with a **2-byte certificate**
   (an empty-clause proof `0`), because the pins alone propagate to a conflict.
   Measured with the campaign's own admission checker and flags
   (`drat-trim CNF proof -p -U -W -I`): stratified sample of 64 cases, 8 in
   each of the 4 shapes x 2 polarities cells, **64/64 agreement** with the
   screen, mean 0.230 s (min 0.121, max 0.287), 2 bytes per certificate
   (`out/screen-validation.json`, `code/validate_screen.py`). A search certificate for the same object family
   costs 8.7-28.1 MB and 13-81 s of checker time; the six retained search
   certificates alone total 136,540,611 B.
3. The 7,042 accepted exclusions outside the propagation partition are exactly
   the union cases that need non-propagation reasoning. That is the precise
   place where any future reuse has to work.
4. Bookkeeping note: on this exact object set (frozen row.cnf + all 125,248
   full 47-pin case formulas) the propagation count is 58,754, not the 62,630
   recorded in `results/k58-pin-node-closures-2026-11-30/summary.json`
   (`propagation_conflicts_superset`). The 62,630 figure must refer to a
   different object set or a stronger propagation procedure; it is not
   reproducible on the frozen family as listed.

## 4. Result B (exact negative): donor-core containment is exhausted

The mechanism behind the six new IDs is: a retained proof of donor case `D` uses
only a subset `U ⊆ pins(D)` of its pins (read off the core clause set), so every
listed case `T` with `U ⊆ pins(T)` is UNSAT by monotonicity, and is admitted by
replaying the donor proof on `T`'s own exact CNF.

I ran that scan to exhaustion over **every retained exact-formula certificate
that exists in the repository**:

| donor set | count | core size (pins used) | coverage | open extensions |
| --- | ---: | ---: | ---: | --- |
| 45 bare-parent certificates (`core-scan/records.jsonl`) | 45 | 15 (555) / 14 (455) of 47 | 1-2 cases | the six, already accepted |
| the six new certificates, replayed with `-c` (`out/core-rescan.json`) | 6 | 15 of 47 | 1 case | none |
| m6 cases 1096, 1097 (never core-scanned before; binary proofs) | 2 | 15 of 47 | 1 case | none |

So 53 of 54 retained exact-formula certificates are scanned, the open-extension
union is **exactly {1044,1047,1189,1198,1281,1285}** and nothing else. (The one
unscanned donor is case 1100's 598,298,715-byte proof. I attempted it: under the
campaign's `-W` flag drat-trim aborts immediately with
`c WARNING: backward mode ignores deletion of (pseudo) unit clause [0] 712 0`,
and without `-W` the check exceeded a 2700 s bound in this contended session, so
it is left as an explicit gap. Its core is unlikely to be smaller than the 15
pins seen everywhere else, but I claim nothing about it.)

Two reasons this is a structural wall, not bad luck.

* **Theorem 1 (propagation closure).** If a donor's core refutation is itself a
  unit-propagation refutation of `row + U`, then every case it covers is
  UP-refutable, hence already in the 58,754. So no sweep over propagational
  certificates can ever produce an exclusion outside the propagation partition;
  only non-UP proofs can. This is why the six new IDs (all non-UP) exist and why
  the 58,754-case RUP layer cannot be mined further at all.
* **Theorem 2 (single-pin merging).** Refuting both polarities `row + U + {l}`
  and `row + U + {¬l}` refutes `row + U`, but because **every** listed case pins
  **every** one of the 43 indicators, any case covered by the merged node is
  already covered by one of the two children. Merging refuted siblings therefore
  adds exactly the union of their coverages: zero gain. The same argument kills
  every resolution/case-split closure built from single-pin splits.
* **Structural reason for the thin coverage.** Coverage of a `k`-pin node is
  about `|R| / 2^k` of the residual set `R` (`|R| = 66,494`): at `k = 15` that
  is `2.03`, which is exactly what is observed (1-2 cases per donor). A donor
  core must be **≤ 12 pins** to cover a dozen or more cases. Every measured core
  uses 14-15 pins, so the mechanism is intrinsically thin in this family, no
  matter how many donors are mined.
* **Symmetry is already spent.** Prior work fixes
  `Aut(edge-level row) = S13 × S9 × S9` on vertices `{17..29}, {35..43},
  {49..57}` (`results/k58-row-00457a253b04-swarm.md` §5), and the case
  enumeration already takes canonical representatives on both `S9` tail blocks
  (`canon_support`). The `S13` acts on the sender block and fixes the case pin
  pattern only when it fixes vertex 17, so it induces no new case. Orbit
  transport gains nothing.
* **The 81 pin-node layer cannot be re-mined syntactically.** Its proofs are
  against `.ultramath/smx2bfozl/m1/work/baseline.cnf` — `p cnf 45527 227690`,
  a different (auxiliary-extended) formulation, not the frozen row
  (17,847 / 169,339). A proof of the stronger baseline formula does not transfer
  to the row formula by clause inclusion, so that layer's coverage rests on the
  earlier semantic layer and cannot be widened by the syntactic mechanism.

## 5. Result C (measured negatives, matched settings)

All timings below are wall clock on the shared VM. Load average was 6.9-8.3 on
4 cores during the interleaved runs, so absolute numbers are contended; only the
interleaved ratios are meaningful, and I claim nothing else.

**(a) drat-trim `-l` certificate compaction is not a reliable optimization.**
Back-to-back baseline replay / trim pass / trimmed replay, same CNF, same flags
`-p -U -W -I` (`out/trim-measurement.json`, `code/trim_certificates.py`):

| case | baseline s | raw B | trimmed s | trimmed B | ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1044 | 80.90 | 28,020,798 | 32.08 | 22,446,322 | 80.1% |
| 1047 | 79.84 | 26,493,174 | 39.91 | 28,434,061 | **107.3%** |
| 1189 | 70.25 | 28,088,646 | 28.21 | 23,646,023 | 84.2% |
| 1198 | 13.14 | 8,696,977 | 12.86 | 13,409,877 | **154.2%** |
| 1281 | 26.93 | 20,997,926 | 13.32 | 17,594,972 | 83.8% |
| 1285 | 33.25 | 24,243,090 | 30.44 | 19,286,837 | 79.6% |
| total | 304.3 | 136,540,611 | 156.8 | 124,818,092 | 91.4% |

Two of the six compacted proofs are **larger** than the originals. Aggregate
byte saving is 8.6%. So `-l` trimming is not the optimization it looks like on
these certificates; the time column is in any case confounded by contention.

**(b) Propagation mode.** Same CNF, same proof, interleaved twice each: default
core-first `64.34 s / 63.99 s` versus `-u` plain propagation
`101.08 s / 107.28 s`. The campaign's default flags are the right ones; `-u` is
about 1.6x worse here.

**(c) My own verifier is slower than drat-trim** on search proofs: 216.81 s
under the same load (3.4x the default `drat-trim`), and 89.96 s versus 17.40 s
in an earlier low-load run (5.2x). An addition-only checker without backward
core checking cannot beat drat-trim, which only checks the ~47% of lemmas that
survive into the core. `rupcheck` is therefore an *independent cross-check* and
the fast screen, not an admission-speed replacement.

## 6. What this implies for the campaign

1. 89.3% of the accepted union is now enumerated (not just listed) by a 1.5 s
   deterministic computation, with 2-byte certificates at 0.295 s each.
2. New parent exclusions cannot come from containment, sibling merging,
   symmetry transport, or any reuse of propagational certificates. They require
   **non-UP proofs on exact `row.cnf` + 47-pin formulas** whose cores are much
   smaller than 14 pins (target ≤ 12).
3. The 81 baseline-encoding node proofs are a dead end for syntactic reuse;
   re-mining them would need the auxiliary-extension semantics to be re-proved
   for every target, and any resulting claim would still need a direct replay on
   the row formula, which cannot be produced from a baseline proof.

## 7. Reproduce

```sh
cd .ultramath/smx51s2by/m1
gcc -O2 -march=native -o code/rupcheck code/rupcheck.c
python3 code/make_case_pins.py                     # writes work/case-pins.txt
code/rupcheck --upscreen <row.cnf> work/case-pins.txt work/up-all.txt
python3 code/partition.py                          # out/rup-partition.json
python3 code/validate_screen.py                    # out/screen-validation.json
python3 code/scan_cores.py                         # out/core-rescan.json
python3 code/trim_certificates.py                  # out/trim-measurement.json
python3 verify.py                                  # re-checks every claim above

# the oracle test that shows my whole-proof mode's rejection is a false negative
# (build: exact target CNF + first 20,759 additions of case 1198 + the 12 units
#  negating addition 20,760; then drat-trim that CNF with the proof "0")
python3 - <<'EOF'
from pathlib import Path
base=[l.strip() for l in Path("work/targets/case1198.cnf").read_text().splitlines()
      if l.strip() and not l.startswith(("p","c"))]
adds=[l.strip() for l in Path("work/raw2/case1198.drat").read_text().splitlines()
      if l.split() and l.split()[0]!='d']
lits=[int(x) for x in adds[20759].split()[:-1]]
D=base+adds[:20759]
Path("work/o.cnf").write_text("p cnf 17847 %d\n"%(len(D)+len(lits))+"\n".join(D)+"\n"
    +"".join(f"{-x} 0\n" for x in lits))
Path("work/o.drat").write_text("0\n")
EOF
.ultramath/smx2ohdb1/m6/bin/drat-trim work/o.cnf work/o.drat -p -U -W -I -t 300   # s VERIFIED
```
