# K58 cap-seven case: reproduction kit (2026-12-05)

Companion to the doc "K58 cap-seven case: combined results and reproduction guide".
It replays every cap-seven package in chain order and re-derives the chart facts independently.

## Contents

- `MANIFEST.tsv` — the 24 archives in chain order: stage, canonical file name, full SHA-256, size,
  replay commands, and what was checked on the verification side (`status_here`).
- `run_all.sh` — finds each archive by hash in a folder you name, unpacks it under `work/`,
  puts predecessor archives next to it, checks `SHA256SUMS`, and runs its replay commands.
  One log per step in `work/logs/`.
- `independent/check_templates.py` — written from the two K16 templates only (no package code):
  44 chart types and multiplicities, unique completions, signatures (U always 0; T 14/14/8),
  largest common rooted subsets (U vs T 12, unlike T 9), the two-spoke blocks (U 120 edges, T 24),
  the 479,644 five-site identifications, and with `--triples` the 982 forbidden chart triples.

## Usage

```sh
./run_all.sh /path/to/folder-with-all-zips 8          # every step, 8 workers
./run_all.sh /path/to/folder-with-all-zips 8 13 13    # one step only (here: traded-anchor theorem)
python3 independent/check_templates.py                # about a minute
python3 independent/check_templates.py --triples      # adds the triple table, 1-2 hours on 2 cores
```

Requirements: Python 3.10+, a C compiler and a C++17 compiler (several packages build their
enumerators and drat-trim). No SAT solver is needed to replay proofs.

## Priorities

Step 13 (traded-anchor theorem, 789 + 229 DRAT proofs) has never finished on the verification
machine (2 cores). Steps 14-24 depend on it. Steps 9 and 10 (broad triangle, equality) were not
replayed either; they feed step 11. Run these first on a machine with more cores.

## Known pitfalls

- `PYTHONSAFEPATH` must be unset (the script does this); otherwise package imports fail.
- Steps 22 to 24 compare rebuilt `.gz` files byte for byte. Python builds that use zlib-ng
  produce different compressed bytes for identical contents, and the replay then stops with an
  `AssertionError`. Fix: in those comparisons compare `gzip.decompress(...)` of both sides.
  Affected lines: `ledger.py` (`assert file.read_bytes()==raw`), and in steps 23-24 also
  `replay.py`, `final_ledgers.py`, `root_tables.py`, and in step 24 `deductions.py`.
  A standard zlib build passes unchanged.
- Each replay can take from seconds to hours; `--full` modes (not run by this script)
  additionally regenerate all geometry.

## What a pass means

A pass means the package's own verifier accepts its certificates and queues. The theorems still rest
on the project's inputs: the classification of good 3-coloured K15s (two templates), and for the
whole-anchor-pair closures (steps 22-24) the completeness of the 115-template K14 catalogue.
