# 954 new second-sender exclusions from bare-base cores

**Result: the listed case-exclusion union on row `00457a253b04` grows from
65,796 to 66,750. All 8,055 open hard parents remain open.** The separate
frozen cover is unchanged at **101,594 CERTIFIED / 11,585 OPEN**. No Lemma L or
Ramsey bound follows. This is accepted Ultramath `smx51s2by` direction d2,
independently replayed here in full.

## The reusable mechanism

The earlier 2026-11-30 bare-core batch proved 222 cases against the weaker base
consisting of the 135,308 `row.cnf` clauses whose variables all lie in the
6,612 edge variables. It then asked only which of cases 0–299 followed. Mining
its actual cores gives a larger consequence set: the used positive pins have
6–14 elements among the 43 indicators. An addition-only RUP theorem remains
valid on a formula with extra clauses, so a node with positive-pin set $S$
certifies every case whose positive pins contain $S$, **provided the node proof
is replayed against that target formula**. That direct replay, not the subset
argument alone, admits each case here.

The target is `row.cnf` plus 47 units: four sender guards and the 43 colour-1
indicators at vertex 17. The frozen case encoder is
[code/k58m7.py](../k58-pin-node-closures-2026-11-30/code/k58m7.py).
Mining and extracting all 222 nodes were performed by m2 in
`.ultramath/smx51s2by/m2/work/finalize_bare_core.py`; the exact admission
records and the 85 used proof nodes are preserved in this package. The node proof
files are additions-only (deletion records removed). No full-row proof is
transferred by merely interpreting a donor relation.

## Independent coordinator replay — complete, not a sample

Every one of the 954 targets was reconstructed from the frozen row, checked
against its recorded case identity, CNF SHA-256 and node proof SHA-256, then run
through a separate coordinator invocation of `drat-trim -p -U -W -I -t 300`:

| quantity | verified |
| --- | ---: |
| shape `455` | 518 |
| shape `545` | 209 |
| shape `554` | 88 |
| shape `555` | 139 |
| **total** | **954** |

All returned exactly `s VERIFIED`, with **0 RAT lemmas in core**, no warnings,
no errors and no failures. Full replay took **198.844 seconds** wall on this VM.
Every checker stdout/stderr is retained under `logs/`; `full-replay.jsonl`
records each case's input identities, result and wall seconds. The exact
aggregate is in [full-replay-summary.json](full-replay-summary.json). The
85 retained proof nodes range from 2 to 9,185 additions; the replay itself,
rather than an assumed size range, is the admission standard.

Frozen row SHA-256:
`9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`.
Packaged checker SHA-256:
`4716575ea135cd3c52a8e3cdd2a60f5d0c994f5757fb14b6217f7ebf657a656b`.

The replay script independently re-created the old 65,796-ID union from the
published component lists and found zero overlap with the 954. Independently
reconstructing the hard-parent family gave 8,128 candidates: 73 already closed
and 8,055 still open. None of the 954 is in that family. Consequently

* **do count:** 65,796 old listed exclusions + 954 new, disjoint IDs;
* **do not change:** the 73 full-parent closures or 8,055 open-hard-parent count;
* **do not infer:** a new effective-case count. The old 28,732 is measured on a
  smaller effective subset whose membership these results do not reconstruct;
* **do not apply these 954 IDs to the separate 11,585-row frozen cover.**

## Reproduce

From the package directory:

```sh
python3 replay_all.py
sha256sum -c SHA256SUMS
```

The replay takes about 3–4 minutes, writes one temporary `replaying.cnf` (removed
on success), regenerates all logs and `full-replay.jsonl` / summary, and exits
nonzero on any mismatch. The package includes the readable checker binary used
for the independent replay. No solver search is launched by this replay and
all ground-formula assertions include the exact case-unit assignments rather
than transferring models.

The source method, extracted-core limitation and potential weak-base leverage
are documented by m2 in `.ultramath/smx51s2by/m2/work/README.md`. Those
heuristics for future weak-base candidates are not new exclusions; only the
pair `(exact target, replayed node proof)` in this package is an accepted result.
