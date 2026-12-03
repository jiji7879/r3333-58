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

No historical source removal is recorded here yet. The initial background
archive is still in progress; this section must be updated from measured
receipts before being treated as a completion report.
