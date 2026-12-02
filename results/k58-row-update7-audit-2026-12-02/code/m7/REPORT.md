# UPDATE 7, direction m7: legacy near-copy proof inventory and replay audit

## Verdict

**Independently checked delimiting evidence; no new parent or case-1500 closure.**

The UPDATE_6 statement reports three verified guard proofs for each of parents
`1166, 10786, 18692, 18927, 63671, 111686`, stored on the user's machine in
`near_row/proofs/`. Those original remote objects are not in the supplied attachment or
located in this workspace. For **10786, 18692, 18927, 63671, and 111686**, I found no
corresponding parent-and-vertex guard CNF, raw/compressed DRAT, or checker replay. All five
are absent from the reconstructed current 65,796-case accepted union. Their historical
UNSAT statements therefore remain **locally unverified provenance claims**, not certificates.

Parent **1166 is different**. Later local work, not the missing remote proof series, retained
exact $F_{18},F_{19},F_{20}$ CNFs, compressed complete DRATs, and verified checker logs for
all three guards. It also has a separate direct bare-parent certificate and is already in the
accepted union. Per the task constraint, I did not replay 1166 again. Its new local proofs are
not evidence that the original `near_row/proofs/` bytes have been recovered.

No solver or fresh DRAT check was launched by m7: 1166 was already independently replayed,
and there was no eligible retained guard proof for another requested parent.

## 1. Sources and search boundary

The primary missing-evidence statement is `attachments/see-what-you-can-qcx4/UPDATE_6.md`,
SHA-256 `f5a0fa3f8f3fa294f5963cf6c51b2b9efdc74555b3370c685e32484b19f434c4`, section 3:

> On row.cnf, six parents closed with three verified proofs each, on the user's machine ...
> Proofs in the user's `near_row/proofs/`. Not yet replayed by the other group.

I checked the current UPDATE_7 bundle, ordinary paths, and archive members. The final
point-in-time scan (`scan_artifacts.py`, output `artifact-scan.json`) covered **969,726
ordinary files and 301 ZIP central directories**, with zero unreadable ZIPs. It found:

* no `near_row` or `near_run` path and no `k58-near-copy.zip` member;
* `near_copy.py` only in the UPDATE_7 bundle/copies made by current workers, not the original
  UPDATE_6 archive;
* no parent-$x$ artifact for the five missing parents. The lexical formulas for 10786, 18692,
  and 18927 under `.ultramath/smwz941g3/m1/work/pairs/cnf/` are unrelated arm-pair tests with
  only **204 or 243 variables and 960 or 1,226 clauses**, not the 17,847-variable row plus 47
  case pins and a guard. The apparent 63671 match is a hexadecimal content address in an
  unrelated wall-campaign JSON file, not a parent ID. No 111686 candidate was found.

The earlier audit `results/k58-near-copy-theorem-2026-11-30/artifact-scan.log` independently
records the same original-artifact blocker. I did not rely on its verdict: the new scan and the
candidate headers were checked again here. This is a bounded statement about the searched
local workspace, **not** about the user's remote filesystem.

## 2. Exact branch identities recovered independently

Frozen input:

* `research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf`
* SHA-256 `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`
* `p cnf 17847 169339`.

`verify_branch_identities.py` loaded the independent enumerators
`results/k58-pin-node-closures-2026-11-30/code/k58m7.py` and
`research/k58-row-00457a253b04/K58-row-update-2/sender_cases/sender_cases.py`.
Their lists are equal on **all 125,248 cases**, and their 47-pin lists agree for every requested
parent. Each list has four sender guards and all 43 signed colour-1 indicators at vertex 17.
The full pin lists are in `branch-identities.json`; their newline-serialized hashes are below.
Here $Z_{17}=\{0\}\cup A_{17}\cup C_{17}\cup D_{17}$.

| parent | shape | $Z_{17}$ | 47-pin SHA-256 |
|---|---|---|---|
| 1166 | 555 | `{0,1,3,6,7,12,33,35,36,37,38,46,48,49,50,51}` | `01b41cad08a1d08bc35a9f757fd45f00cf3fc600ef64eba1a9cd71521a9a36af` |
| 10786 | 555 | `{0,8,10,11,13,15,30,31,33,35,36,45,49,50,51,52}` | `3a71dff54b0016ded6399f832251cc5503ab2af30cc724620662e8aa87d40da1` |
| 18692 | 455 | `{0,1,3,8,10,30,33,35,36,37,47,49,50,51,52}` | `ffd6449272fe2e1f958a484ed36b6e1736661ad1934a2c737ee664385ed35eca` |
| 18927 | 455 | `{0,1,3,8,10,33,34,35,36,37,47,48,49,50,51}` | `7dadcd3ee6732617f85cb2c56b526dabb412f634b1623f699e93d9b52e9b8ced` |
| 63671 | 455 | `{0,3,5,8,10,34,35,36,37,38,45,46,48,49,50}` | `7d833c1869da561de72bd90671f8b8779f4d15d93280bf641d488a20c7db6bb2` |
| 111686 | 545 | `{0,4,9,11,14,15,31,32,35,36,44,45,49,50,51}` | `3c218b5555ed1e378b47b69112c11a44c480bdf239671b994b609f85de3e4aed` |

The accepted-union reconstruction in the same script follows
`results/k58-upscreen-2026-12-01` exactly and has 65,796 IDs. Membership is true only for 1166
among these six.

## 3. Reference guard parameters are not historical CNF identities

UPDATE_6 describes a sequential-counter guard, at most 13 of the non-root inputs. The current
UPDATE_7 `near_copy.py` (SHA-256
`0ae5f70232d4eb1419f5b23cf440c0e3569a35b57f9bf7d0e18fcee34219b3a5`) has the same
`at_most` pattern and default threshold. For each $x=18,19,20$, the frozen row contains the
positive root colour-1 unit (variables 70, 74, 78 respectively), so at most 13 non-root inputs
is the stated at-most-14 constraint including the root.

I exhausted the **projection** of the attachment's Sinz encoding over all $2^{15}$ and $2^{14}$
input assignments. A separate Horn least-model evaluator was itself checked against explicit
auxiliary enumeration on seven small configurations. Every projection agrees exactly with the
cardinality predicate. The resulting per-$x$ reference parameters are:

| parents | non-root inputs | satisfying projections | auxiliary vars | counter clauses | top variable | total clauses with row + 47 pins |
|---|---:|---:|---:|---:|---:|---:|
| 1166, 10786 | 15 | 32,752 / 32,768 | 182 | 365 | 18,029 | 169,751 |
| other four | 14 | 16,383 / 16,384 | 169 | 338 | 18,016 | 169,724 |

Thus the counter's fresh variables start above row variable 17,847 and do not collide with it.
These checks establish the semantics of the **current reference encoder only**. Without the
original generator version, command line, exact CNF/hash, and proof hash, they cannot establish
that a historical proof targets these bytes. The current script defaults to `capped.cnf`;
UPDATE_6 says the six closures used `row.cnf`, so that command-line provenance also matters.

## 4. What actually exists for 1166

`local-proof-inventory.json` records paths, byte counts, hashes, and checker-log properties. The
three later local formulas are `row.cnf + 47 pins + 16 direct guard clauses`, with **no auxiliary
counter** and `p cnf 17847 169402`. They are consequently not the sequential-counter formulas
parameterized above, although their guard semantics are equivalent.

| x | CNF SHA-256 | raw DRAT bytes / SHA-256 | gzip SHA-256 |
|---|---|---|---|
| 18 | `df7109caea4a48e2b652c278212ce61db8b77b05316426c48bb40bbc9c60ea3c` | 689,303,321 / `98c2266d06c240782627dd1e851becea9c37be8b39264ebb541766ad5be180df` | `15d7817be89740137806fc2065b787e0c47034a82a4a29c8f88abc7d43ddae05` |
| 19 | `693cf95fece46f88e1ed390105d433ed7cace5d66af222b956b778fc4e0b6fd2` | 689,038,621 / `fe6d94ee6c1b1822651e20224ac09e30f048f1fc9c25d5e57c79ce372badbd74` | `eb03771604d7440814ad5907947203c326589d179f3c963ed6d9099354165c5d` |
| 20 | `fcb136cc9ecd831b6be55b981561dfdfcaea6a69ba64f62f9bcff3200bf0ee11` | 574,781,474 / `f2f2cc91814886571dd0ffac8baa801479a0b349ffdcf1ed0f0093064b1bda3f` | `b67a65c8b5bdd5433a8b4ad4635283f5dea04bcc61f32496f5ff3f327dfdee34` |

The retained compressed proofs are at `.ultramath/smx40e671/m1/drat/row1166-x18.drat.gz`,
`.ultramath/smx40e671/m2/work/proof.drat.gz`, and
`.ultramath/smx40e671/m3/proof_x20.drat.gz`, respectively. Plain proofs also remain for x18/x19;
x20's plain bytes are recoverable from its checked gzip stream.

Running the existing **metadata-only** verifier produced `1166-metadata-verify.log`:

```
status: PASS
bare_formula_normalized_identical: true
guard_formulas_and_all_proof_hashes: true
all_four_retained_checks: s VERIFIED
```

That command reads and hashes the objects; it does not rerun a DRAT checker. It also checked the
three formula constructions and raw/gzip round trips. The retained backward checker logs for all
three guards report `s VERIFIED` and zero RAT core, but each has 112 pseudo-unit deletion
warnings. Therefore they are not warning-free logs.

There are stronger existing checks for two guards:

* **1166/F19:** `.ultramath/smx40e671/m2/work/drat-trim-forward-RUP.log` — forward `-f -U`,
  `s VERIFIED`, **0 RAT core, 0 WARNING lines**, 210.511 s. A separately rebuilt coordinator
  replay is also recorded in `results/k58-lemma-d-instances-2026-12-01/independent-replay-1166-19.log`
  with matching CNF/raw-proof hashes, return code 0 and `s VERIFIED`; that backward-mode excerpt
  is not warning-free.
* **1166/F20:** `.ultramath/smx40e671/m3/drat_trim_x20_forward.log` — forward `-f -U`,
  `s VERIFIED`, **0 RAT core, 0 WARNING lines**, 168.590 s.

These are audits of retained prior checks, **not fresh m7 replays**. They explain why repeating
1166 was unnecessary and would have violated the assigned scope.

## 5. Precise blocker and acceptance protocol for the other five

For each parent `$p\in\{10786,18692,18927,63671,111686\}$` and each required $x$, the original
expected producer names are `near_row/proofs/${p}_x${x}.cnf` and `.drat`. To recover a certificate,
the following chain is still needed:

1. **Provenance and target:** original `near_copy.py` version/hash and invocation, proving the
   base was the frozen `row.cnf` rather than its default `capped.cnf`; exact CNF bytes or a
   deterministic regeneration with a recorded CNF hash.
2. **Branch/guard identity:** check against the parent pins and $Z_{17}$ in
   `branch-identities.json`; check the sequential counter's polarity, fresh-variable range,
   and model-extension semantics, or prove equivalence to a direct at-most-14 clause encoding.
   A matching parent number or a semantic description alone is insufficient for replay.
3. **Complete proof:** retained raw DRAT (or a verified compressed round trip), its byte count
   and raw SHA-256, with no timeout, truncation, or partial-proof inference.
4. **Independent replay:** run `drat-trim` on that exact target; require exit 0 and `s VERIFIED`.
   Report every warning and RAT-core count separately. If warning-free RUP-only evidence is
   required, use a suitable forward `-f -U` check (or a checked transformation) rather than
   silently treating backward warnings as strict success.
5. **Parent assembly and ledger delta:** the original three-refutation route needs the proved
   Theorem-C hypotheses and all three $F_x$; a two-refutation route additionally needs the
   separately accepted two-near-copy theorem applied with its exact hypotheses. Only then
   recompute union membership. Do not count 1166 again, and do not infer case-1500, row-cover,
   or Ramsey progress from any of these legacy parents.

If only a raw historical proof arrives without its exact CNF/producer identity, it is not yet
replayable. If the proof was produced against a different but semantically equivalent encoding,
a new direct-target solve or an explicit checked proof transformation is required.

## 6. Reproduction and evidence files

From `.ultramath/smx5jyx8o/m7/`:

```sh
python3 scan_artifacts.py > artifact-scan.json
python3 verify_branch_identities.py > branch-verify.log
python3 make_local_inventory.py > local-inventory-check.log
python3 ../../../results/k58-case1166-row-closure-2026-12-01/verify.py \
  > 1166-metadata-verify.log
```

All four are read-only with respect to source artifacts and invoke no SAT solver or DRAT
checker. The first takes about 73 s here; the metadata hash pass about 7 s; the branch check
about 18 s. Source script hashes and all generated machine data are retained beside this report.
`SHA256SUMS` authenticates the m7 report/evidence files themselves.
