# Lossless Ultramath campaign archive — 2026-12-03

## Purpose and preservation boundary

This storage pass retains **every ordinary file, directory and symlink** of each
selected historical workspace, including raw DRAT/LRAT material, formulas,
logs, scripts and solver scratch. It uses zstd-compressed tar archives and
SHA-256 inventories. It does **not** re-audit old mathematical claims or promote
solver timeouts, incomplete traces or historical reports into certificates.

The archives and their per-file JSONL manifests stay in
`.ultramath/campaign-archive/<swarm>/`. That tree is Git-ignored: no
multi-gigabyte proof archive is committed or pushed. `verification.json`,
`drat-replay.json` and `retirement.json` there are the operational receipts.
The compact completion report will be stored here after each run.

This is distinct from `tools/archive_ultramath_history.py`. That older tool
explicitly selects bounded text/witness files and excludes raw proof suffixes;
it is not a complete backup and is not used for these trees.

## Safety and replay procedure

`tools/lossless_ultramath_archive.py` accepts exactly one named directory under
`.ultramath`. It creates a per-file manifest before compressing with
`zstd -6 -T2 --long=27`, writes the archive under `.part`, and promotes it only
after the tar/zstd subprocess succeeds. It then requires all of the following:

1. `zstd -t` succeeds on the complete archive.
2. A fresh streaming decompression covers exactly the indexed files,
   directories and symlinks, with no extra or missing members.
3. Every file's streamed SHA-256 and size matches its manifest; symlink targets,
   file types, permissions, numeric ownership and modification times match.
4. A selected CNF/DRAT pair is streamed **out of the completed archive** into a
   temporary rehydration directory. The trusted checker must exit zero and
   print `s VERIFIED`, without `-w` warning suppression.
5. Immediately before pruning, every source file is hashed again and all names,
   types and metadata are compared with the manifest. An added, removed or
   changed entry aborts pruning. Only known duplicate file/symlink entries are
   unlinked; directories are removed deepest-first when empty, never by a
   recursive blanket deletion. No archive is deleted by this workflow.

Tests cover archive corruption, metadata/symlink preservation, a real
rehydrated DRAT check, successful guarded source removal, an added-file abort,
and an equal-length/content/hash-differing source abort with restored mtime.
Run `python3 -m unittest -v tools.test_lossless_ultramath_archive`.

The input directories are checked for live process references and recent write
activity before archival. Historical swarm identifiers being absent from the
current chat's registry does **not** establish that a source is inactive.
Archives are processed one at a time to limit disk and bandwidth contention.

## Rehydrating

From the repository root, for a retired `<swarm>`:

```sh
zstd -dc .ultramath/campaign-archive/<swarm>/<swarm>.tar.zst | tar -x
```

This reconstructs `.ultramath/<swarm>` in its original location and layout.
Extract into a different repository-root-relative working directory to inspect
without restoring the original location. The archive is trusted as the exact
measured copy of its source, but extraction is not an assertion that old
absolute symlinks point into the extraction directory; those link bytes are
preserved exactly rather than silently rewritten.

The original receipt names the DRAT pair checked after rehydration. Temporary
proof extraction is deleted after a successful replay; the hash, command,
checker identity and full checker log are retained in the bundle. The archive
can be independently revalidated without its old source by:

```sh
python3 tools/lossless_ultramath_archive.py <swarm> --verify-only
```

## Current status

The first selected tree is `smx2bfozl` (about 16 GB logical data, approximately
27,200 files). Its latest file write was 2026-11-29; no live process reference
was found before starting. Its selected replay is
`m6/proofs/P0_pivot.cnf` with
`m6/proofs/P0_pivot_63d40828.drat`. An independent original-path sanity check
before archival returned `s VERIFIED` (exit 0) using
`.ultramath/smx2ohdb1/m6/bin/drat-trim`; this does not replace the required
fresh archive replay.

A preliminary probe picked `m3/proofs/added_edges/010_5v_5l.{cnf,drat}` by name.
The pinned checker returned `s NOT VERIFIED`; therefore that file is **not** the
retirement replay and no pruning was based on it. All its original bytes remain
covered by the whole-tree archive. A separate relative-path attempt failed to
open the formula; absolute-path and copied-file checks both succeeded for the
selected pivot proof. These path quirks are why archives are replayed from
known temporary absolute paths.

`smx71kety` is excluded for now: another session's live `smx7co87u` worker
instructions refer into it. No assumption of safe deletion was made from its
old identifier. Other sessions' files, `.scratch` material outside this pass,
and the unrelated repository changes remain untouched.

### Completed receipts

The first archive has now completed and its receipt is recorded below.

## 1. `smx2bfozl` — completed

- Original manifest: **27,208 files, 61 directories, 4 symlinks**;
  16,070,488,087 logical file bytes and 16,152,956,928 allocated file bytes.
- Archive: **2,693,393,850 bytes**, SHA-256
  `5e595f4a59f8d311c93e228932ee2fe1cbaa1e6d903e73e05af3d6336d4e808a`.
  Including manifest, logs and receipts, the retained bundle occupies
  2,694,846,590 bytes of logical file data.
- Validation: zstd integrity passed; all **27,273** archive entries matched the
  manifest's paths, types, payloads and recorded metadata.
- Replay: freshly rehydrated `m6/proofs/P0_pivot_63d40828.drat` against its CNF
  returned **`s VERIFIED`**, checker exit 0, 0 RAT lemmas, no `-w`. Checker
  SHA-256: `dad6a5ffbec31f137711a3ebc44dd7cc5505ec74697824d0a75898421663d454`.
- Retirement: after re-hashing every source, **27,212** ordinary files and links
  were unlinked and the 61 now-empty directories removed. The old source path
  is absent; its archive and all receipts remain.
- Independent post-retirement check: `--verify-only` again passed zstd
  integrity and all 27,273 streamed entry comparisons.
- Storage sizes: source files occupied 16,152,956,928 allocated bytes (not
  counting small directory overheads). The retained archive bundle, including
  its directory, manifest, logs and receipts, occupies 2,694,864,896 allocated
  bytes. The source-file-minus-retained-bundle reduction is 13,458,092,032
  bytes. The rounded `df -h` snapshots moved from `181G used/66G free` to
  `171G used/76G free`; because other sessions wrote concurrently, that net
  filesystem change is not attributed solely to this cleanup.

Small local copies: [verification](verification-smx2bfozl.json),
[DRAT receipt](drat-replay-smx2bfozl.json),
[retirement receipt](retirement-smx2bfozl.json),
[full checker output](drat-replay-smx2bfozl.log), and
[post-retirement verification log](verify-smx2bfozl.log).

## 2. `smx24rf10` — completed

- Original manifest: **13,724 files, 4,176 directories, no symlinks**;
  12,452,641,200 logical file bytes. Its source-file allocation was
  12,481,748,992 bytes (before directory overheads).
- Archive: **3,750,172,982 bytes**, SHA-256 `c12d45c85fec99091130625a12ae0d8e98e48b507790dd24caee3ff9621bae8e`.
- Full streamed verification matched all **17,900 entries**,
  including every file hash and every directory record.
- Rehydrated replay: `m5/work/certificates/r33_k6_2col.drat` returned
  **`s VERIFIED`**, checker exit 0, without `-w`. CNF SHA-256
  `572a1140f63fa85963bdc1b086cf7e5d11d2e8aa907d9c9f170ae5f9c4144188`; proof SHA-256 `f771a7b279abd590ab128b6a6ef38bef8d7d20bbf7cacf0835ac428810a71621`.
- **13,724** validated file duplicates and the empty
  directories were unlinked. The original source path is absent.
- An independent post-retirement `--verify-only` pass again checked the whole archive.
- Retained bundle allocation, including metadata and receipts: **3,751,030,784 bytes**;
  logical file data: 3,751,008,585 bytes. Rounded filesystem snapshots moved
  from `173G used/73G free` to `167G used/79G free`; other sessions wrote concurrently,
  so these net figures are not claimed as isolated cleanup savings.

Receipts: [verification](verification-smx24rf10.json),
[DRAT replay](drat-replay-smx24rf10.json),
[retirement](retirement-smx24rf10.json),
[checker output](drat-replay-smx24rf10.log), and
[post-retirement validation](verify-smx24rf10.log).

## 3. `smwwdcyxb` — completed

- Original manifest: **28,347 files, 7,902 directories, no symlinks**;
  9,520,888,297 logical file bytes. This includes the retained
  entrance proof store and the 9,520,888,297-byte source's other
  solver and report material. The entrance store's mathematical scope remains
  the earlier scoped acceptance, not a new proof made by this storage pass.
- Archive: **8,537,550,105 bytes**, SHA-256 `3195d5320c639ad743b7e1a0a9b5707a4336bffea36d9844b2da59ca230dc05a`.
- Verification matched all **36,249 entries**,
  including 28,347 file payloads. Much of the large proof store was already
  gzip-compressed, so its smaller compression ratio is expected.
- Replay: freshly rehydrated `m1/k16-regular/k16-deg0eq1.drat` returned
  **`s VERIFIED`**, checker exit 0, 0 RAT lemmas, without `-w`. CNF SHA-256
  `a35592a95184004abca947584b59eada0c43dbc2ec09cb214bbbedfed14284e9`; proof SHA-256 `b4329092910f06cfdf583dd210014f5e060abcf7dc00d89424e95bff18139b2e`.
- An earlier small `m3/.../iter00.drat` probe returned `s NOT VERIFIED` and was
  therefore not used for retirement. It is, nevertheless, retained byte-for-byte
  in the complete archive. No negative probe discarded evidence or changed any
  mathematical acceptance scope.
- **28,347** validated file duplicates and 7,902 empty
  directories were unlinked. The old source path is absent.
- An independent post-retirement `--verify-only` pass checked the whole archive.
- Source-file allocation was 9,600,409,600 bytes; retained bundle
  allocation, including metadata and receipts, is **8,539,262,976 bytes**. The
  source-file-minus-retained-bundle reduction is 1,061,146,624
  bytes. Rounded filesystem snapshots moved from `168G used/78G free` to
  `169G used/77G free`; concurrent writes mean these net snapshots are not an
  isolated compression saving.

Receipts: [verification](verification-smwwdcyxb.json),
[DRAT replay](drat-replay-smwwdcyxb.json),
[retirement](retirement-smwwdcyxb.json),
[checker output](drat-replay-smwwdcyxb.log), and
[post-retirement validation](verify-smwwdcyxb.log).

## Close-out inventory and scope

This pass completed the three named workspaces above. It did **not** compress
all ~115 GB originally reported under `.ultramath`, and it did not delete
`.scratch` or any other session's new work. Specifically, `smx71kety`,
`smx7co87u`, and the remaining unprocessed historical trees are untouched
(apart from read-only inspection).

The three sources had **38,235,115,520 source-file allocated bytes** in aggregate.
Their retained bundles now occupy **14,985,158,656 allocated bytes**, including
archive manifests and operational receipts. The source-file-minus-bundle
comparison is **23,249,956,864 bytes**; this excludes former directory
overhead and is not a claim about net `df` changes while other sessions run.
No archives were committed to Git. Only tools, small receipts and reports were
committed. `.ultramath/campaign-archive/` retains the actual compressed files.

Each source was checked for live process references before work. Every retired
source had a whole-archive integrity/content/metadata check, an explicit fresh
DRAT replay, a complete source pre-prune rehash, a checked duplicate-only removal,
and a separate post-retirement archive verification. No unbounded `rm -rf`,
proof-suffix selection, or unverified source-bank deletion was used.

This is byte and workflow verification, **not a re-audit of 81,422 archive
entries or a new Ramsey-bound claim**. An archived historical file can contain
incomplete or invalid attempts; one selected proof per archive demonstrates
retention and rehydration, not the correctness of every old solver run.
