# D2 — cached non-terminal receipt promoted to terminal answer (wall-983774)

Member m2, swarm smx59ueb4. Direction d2. Run date 2026-12-01, all timestamps UTC.
No tracked file was modified; nothing outside `.ultramath/smx59ueb4/m2/` was written.
Two inputs were read-only copies: the controller source (`.scratch/wall983774/base/K58_wall_campaign`)
and one negative-control fixture directory.
Only side effect outside my directory: importing the bundle's modules made Python
write `__pycache__/conquer.cpython-312.pyc` and `__pycache__/shared_backend.cpython-312.pyc`
inside the bundle's already-existing `__pycache__`. No source, receipt or answer
file in the bundle was modified (checked with `find -newermt`), and the bundle's
`conquer.py` still hashes `61b4d7a2…`.

## Verdict

1. **The defect reproduces today, unchanged, in the shipped controller.** A
   `parent/receipt.json` whose status is the unrecognised string
   `VERIFIED_UNSAT_BY_COVER`, with no proof, no model and no children, is
   returned as a cache hit and copied verbatim into `answer.json` as the
   top-level status. Exit 0. `answer.json` sha256 below.
2. **Not globally fixed — fixed in a review overlay only.** The guarded
   controller exists (sha `f3f47cc8…`, written 2026-11-27 07:42) and is used by
   the later attachment review, but the byte-identical copy audited and shipped
   (`dist/k58-wall-983774-audit.zip`) is the unguarded `61b4d7a2…`. No `dist/*.zip`
   ships the guarded file. The same defect class in the adaptive-wall lineage
   *was* fixed in tracked code (`tools/adaptive_wall/campaign_cache.py`), but
   only as an installer you must run per campaign copy, and the original buggy
   `frontier.py` (`d6d49c41…`) is still present in 6 on-disk copies.
3. **No reachable production closure was received through this route.** In the
   reachable bundle snapshot every `receipt.json` status is `OPEN` or
   `VERIFIED_UNSAT`, and all 4 `answer.json` are `OPEN` with `children {0,1}`.
   The synthetic receipts are the only carrier of the unrecognised string.
   Boundary: the 43.8 MB evidence ZIP (sha `47bd1aa5…`, 1,101,974 receipt slots)
   and the 3,066-parent replay ledger are **not** in the repo, so the full
   corpus is unchecked, not cleared.

## 1. The defect: exact path

`K58_wall_campaign/conquer.py` (sha256 `61b4d7a2f91951f4bd5e0f4a77ccdae5515c824b096dec47e6b086ab8a4328e3`):

```
26  memo=work/'receipt.json'
28  if memo.exists():
29      old=json.loads(memo.read_bytes())
30      if old['query']!=sha(raw):raise ValueError('output belongs to a different formula')
31      if old['status']=='VERIFIED_UNSAT':   … proof hash + rup replay …
38      if old['status']=='VERIFIED_SAT':     … model hash + check_model …
43      if old['seconds']>=seconds and old.get('backend','cadical')==backend:return old
…
90  final=dict(**identity,policy=policy,backend=backend,certified_input=cert['representative'],
              status=root['status'],root=root,children={})
```

Line 43 is the fail-open: *every* status not caught by 31/38 is returned when its
own `seconds` field is at least the requested budget, and line 90 copies
`root['status']` into the answer. Nothing checks that the status is one the
controller can itself produce. The controller only ever writes `OPEN`,
`VERIFIED_UNSAT`, `VERIFIED_SAT`, so any other string is by construction not
evidence.

Preconditions, stated exactly: the cached receipt must hash-match the query
(`old['query']==sha(raw)`) and its `seconds` field must be ≥ the requested
budget. A forged receipt satisfies both trivially; so does a receipt copied from
a longer run into a shorter re-run, or one written by a different tool that
reuses the same filename. `backend` must match (`'cadical'` by default, since
`backend='auto'` maps to `cadical` when `seconds<3`).

## 2. Reproduction (this run)

Fixture (copy of the coordinator's negative control, unmodified except that the
`DO_NOT_USE_AS_EVIDENCE.txt` marker was dropped in my copy):

```json
{"backend":"cadical","query":"d69970e19ddadfad5057ffaf8ffbd1354f957a4003852dc2b6b8aeff63cb3004",
 "seconds":0.025,"status":"VERIFIED_UNSAT_BY_COVER"}
```

`d69970e1…` is sha256 of the live-0 strengthened parent CNF (same formula the
audit used). Driver `repro/d2_repro.py` imports the bundle's `conquer.py`
**unmodified** and calls `conquer.conquer(0, 0.025, work, 'parent')`. Two module
globals are rebound first, `campaign_solver.HERE` and `cover_proofs.HERE`,
because the extracted bundle's compiled helpers carry mode 0644; the bytes are
identical to the bundle's (`relabel d68c2e8b…`, `drat-trim 3ce2de31…`, both
verified with sha256sum side by side). That rebinding touches only the location
of the two helper executables; no logic is replaced.

Command (exit 0, wall 1.3 s):

```
python3 d2_repro.py <bundle> <work> <tools-parent> 0.025
```

stdout:

```
controller: …/K58_wall_campaign/conquer.py
seeded receipt: {"backend":"cadical","query":"d69970e1…63004","seconds":0.025,"status":"VERIFIED_UNSAT_BY_COVER"}
returned status: VERIFIED_UNSAT_BY_COVER
children: {}
root keys: ['backend', 'query', 'seconds', 'status']
answer.json: {"backend":"auto", …,"children":{},"index":0,"n":14,"pair":["00000","01022"],
  "policy":"parent","root":{"backend":"cadical","query":"d69970e1…","seconds":0.025,
  "status":"VERIFIED_UNSAT_BY_COVER"}, …,"status":"VERIFIED_UNSAT_BY_COVER"}
ANSWER_STATUS {"status": "VERIFIED_UNSAT_BY_COVER"}
```

Produced artifact: `repro/d2-forged/answer.json`, sha256
`daabfc33a6a434a047f4664abac185e56dede3788b407c3ae4033084fa009e27`.
`repro/d2-forged/parent/receipt.json` sha256 `ab95eb25c2…fc9b`.
No proof, model or child proof exists anywhere in that directory, and the run
still exited 0. (The audit's own recorded output is
`results/wall-983774-2026-11-27/coordinator/cache-defect-reproduction.json`;
it agrees, and its top-level `backend` differs only because it was produced
through the CLI with `--backend cadical`.)

### Differential on the same real fixture

To rule out "the guarded controller only refused because the seeded receipt
lacked identity fields", the receipt was re-seeded with the real
`base_sha ae90931dc6cd4821…` and `color null` from `campaign_solver.strengthened
(live_at(0))`, so every identity check can pass and the status whitelist is the
only remaining gate. Same driver, same fixture, `seedmeta` mode:

| controller | outcome | `answer.json` |
|---|---|---|
| shipped `61b4d7a2` | exit 0, `returned status: VERIFIED_UNSAT_BY_COVER`, root keys include `base_sha`,`color` | `c7b7757c3dac3d757d704639ed2641e16e7f83dde79584c4d64ea1388a585d2f` |
| guarded `f3f47cc8` | exit 1, `ValueError: unsupported direct receipt status` (`conquer.py:33`) with the physical receipts already replayed | untouched (sha `a90eab03…`) |

That is the minimal witness: identical input, identical identity, the only
difference is whether the controller accepts a status it cannot itself produce.

## 3. Guard test for adoption — `repro/guard_test.py`

Minimal, self-contained: a 2-clause synthetic CNF, a seeded `receipt.json`,
direct calls to the controller's `run()`. No bundle data, no solver needed for
the two cache-hit cases. It fails on the shipped controller and passes on the
guarded one, so it works as a differential regression test.

```
python3 guard_test.py --bundle <bundle> --controller <dir containing conquer.py>
```

| case | shipped `61b4d7a2` | guarded `f3f47cc8` | required |
|---|---|---|---|
| `unrecognised-status-cache-hit` (`VERIFIED_UNSAT_BY_COVER`, 5.0 s ≥ 1 s) | **returned `VERIFIED_UNSAT_BY_COVER`** | `ValueError: unsupported direct receipt status` | REFUSED |
| `open-cache-hit` (`OPEN`, 5.0 s) | returned `OPEN` | returned `OPEN` | OPEN |
| `open-under-budget` (`OPEN`, 0.5 s < 1 s) | solved fresh → `VERIFIED_SAT` | same | VERIFIED_SAT |
| `terminal-without-proof` (`VERIFIED_UNSAT`, no blob) | `FileNotFoundError` | `FileNotFoundError` | REFUSED |

Exit: shipped **3/4 (exit 1)**, guarded **4/4 (exit 0)**. The single failure row
is the defect; the other three rows are the positive controls that keep the test
from passing vacuously. Feasible adoption: drop it next to the controller as
`test_conquer_cache.py`; it needs only `--bundle`.

## 4. Minimal patch (proposal, not applied)

The guarded implementation already exists and I tested it: `conquer.py`
sha `f3f47cc8edd05c4c8553e0443f4a439e7e38e276701c9b504321fd2fb4c04496`,
present at `.ultramath/smwyob8l4/m3/installed/conquer.py` and byte-identical at
`.scratch/review-attachments-v1/audited-K58/conquer.py`. Its cache contract:

```python
DIRECT = {'OPEN', 'VERIFIED_SAT', 'VERIFIED_UNSAT'}
def cached(raw, meta, work):
    … require(old['query']==digest and old['base_sha']==meta['base_sha'] and old['color']==meta['color'])
      require(status in DIRECT, 'unsupported direct receipt status')
      require(seconds finite and > 0); require(backend in ('cadical','shared'))
      VERIFIED_UNSAT -> proof identity (query, sha, bytes) + rup replay
      VERIFIED_SAT    -> model identity + check_model
    return old
…
    if old['status']=='OPEN' and old['seconds']>=seconds and old.get('backend')==backend: return old
```

The smallest change that removes the reproduced failure, if the full overlay is
too large to adopt, is two lines in `conquer.run`:

```diff
     if memo.exists():
         old=json.loads(memo.read_bytes())
         if old['query']!=sha(raw):raise ValueError('output belongs to a different formula')
+        if old.get('status') not in ('OPEN','VERIFIED_SAT','VERIFIED_UNSAT'):
+            raise ValueError('unsupported cached status')
         if old['status']=='VERIFIED_UNSAT': …
…
-        if old['seconds']>=seconds and old.get('backend','cadical')==backend:return old
+        if old['status']=='OPEN' and old['seconds']>=seconds and old.get('backend','cadical')==backend:return old
```

I did not apply it anywhere: `conquer.py` is untracked owner-bundle code
(`git ls-files` matches no `conquer.py`), and re-issuing the bundle is the
owner's call.

## 5. Sibling cache/receipt paths, same pattern or not

| path | reuse rule | classification |
|---|---|---|
| `K58_wall_campaign/conquer.py:43` `61b4d7a2` | any status with `seconds>=budget` | **fail-open, reproduced** |
| `K58_wall_campaign/frontier.py` `d6d49c41` | `if all(old.get(k)==v …): return old` — identity only, no status check, no replay | **same class, unfixed bytes**, 6 copies on disk |
| `tools/adaptive_wall/campaign_cache.py` (tracked) | unknown status → `CACHE_INVALID`, terminal → hash + strict replay | **fixed, tracked**, 17 unit tests pass (`research/hygiene-revisit/checks/campaign_cache_tests.log`); the tracked audit asserts `CACHE_INVALID not in frontier.DEAD` (`audit_campaign_cache.py:71`) |
| `tools/adaptive_wall/install_campaign_cache_fix.py` | patches `frontier.py` only when its sha256 equals `d6d49c41…` | fix is per-copy opt-in |
| `review/native-cache/native-patch/frontier.py` `3ededc29` (tracked) | `replay_receipt(...)` on every hit | fixed variant |
| `shared_backend.py:29-31` + `engines/shared/shared_conquer.py` | launches a fresh subprocess with `--no-reuse`, maps `SAT→VERIFIED_SAT` (model checked) and `UNSAT→VERIFIED_UNSAT` (checker run) before returning | no stale status reaches the caller; its checker call passes `-w` (D1's axis) |
| `tools/run_wall_300.py` | no reuse at all; one fresh subprocess + one fresh checker run per record; requires exit 0 **and** an exact `s VERIFIED` line | no cache path (uses `-i -w`, D1's axis) |
| `.scratch/solver50/original/K58_wall_50k/cheap.py:163-169` | block cache keyed by `keyhash` = block index + cap + flags + exact cell list; on hit the stored `records` (and their statuses) are reused with no replay | same class, weaker: key binds the exact cells, so a hit needs a matching key, but a planted/imported block is trusted |
| `cheap.py:64-72` `certify()` | returns `UNSAT_SORTED_ARM` from the existence of a `.json` table and a membership test, without replaying in this invocation | metadata-as-evidence shortcut |
| `.ultramath/smwyob8l4/*/conquer.py`, `.scratch/review-attachments-v1/audited-K58/conquer.py` `f3f47cc8` | `DIRECT` whitelist + `OPEN`-only budget reuse | **fixed, unshipped** |

## 6. Ship status of the fix

`dist/*.zip` inventory (unzip -l, `conquer.py` count): exactly one zip contains a
controller, `dist/k58-wall-983774-audit.zip` (2026-11-27 04:47), and its
`.ultramath/smwyfnpf0/m6/src_conquer.py` is byte-identical to `61b4d7a2…`. The
other 26 zips, including `k58-solver.zip`, `k58-updated-solver.zip`,
`adaptive-wall-solver.zip` and `cache-fail-closed.zip`, contain no `conquer.py`.
So the guarded controller has never been distributed; it exists only as a working
copy in a member directory. `cache-fail-closed.zip` (26 Nov) ships the
adaptive-wall fix, not this one.

## 7. Historical production closures — evidence and boundary

* Reachable bundle: 36 `receipt.json` → `{OPEN: 13, VERIFIED_UNSAT: 23}`; no
  receipt carries any other status. 4 `answer.json`
  (`campaign/deeper-panel/{41638,553344,849689,913275}`) → all `OPEN`, all
  `children ['0','1']`, `policy adaptive`.
* Repo-wide, `VERIFIED_UNSAT_BY_COVER` appears only in audit prose, the two
  synthetic negative controls, and controller sources — never in a campaign
  receipt or answer.
* Therefore: **no reachable record shows a closure received through the cache
  rather than a direct strict run.** The route is live but unexploited in what
  is present.
* Not checked, and stated as such: the 43.8 MB evidence ZIP (sha
  `47bd1aa500756d70dce15b7680f83a290ee13e81c618f8ecae62583ab6fbef7b`), the
  solver ZIP (`3324b778…`), the 3,066-parent replay ledger and the
  1,101,974-slot receipt corpus are not in this repo. A scan of those needs the
  archives; nothing here should be read as clearing them.

## 8. Residual risk after the guard, and the limit of this result

* The guarded and tracked replays still shell out to `cover_proofs.rup()`, which
  invokes `drat-trim … -i -w`. So even a fail-closed cache re-validates a proof
  with warning suppression. This finding does not depend on `-w` (the forged
  status carries no proof at all), but the two defects compose: `-w` widens what
  counts as a successful replay on the paths that are guarded. That is d1's
  axis; the intersection is that `conquer.cached`'s "strict replay" is not strict.
* A cached `VERIFIED_SAT`/`VERIFIED_UNSAT` is replayed every reuse in the
  guarded controller, so the guard is not merely a status filter.
* What I did not do: no full-archive scan, no re-issue of the owner bundle, no
  edit to `conquer.py` or any tracked file, no run of the 3,066-parent replay.

## Files

* `repro/d2_repro.py` — end-to-end reproduction driver (rebinds two `HERE`s);
  `seedmeta` mode re-seeds the real per-branch identity for the differential.
* `repro/guard_test.py` — differential guard test (4 cases).
* `repro/d2-forged/` — produced fixture and `answer.json` (sha `daabfc33…`).
* `repro/d2-meta-shipped/` vs `repro/d2-meta-guarded/` — the seeded differential
  (`answer.json` sha `c7b7757c…` vs untouched `a90eab03…`).
* `repro/fixed-controller/conquer.py` — copy of the guarded `f3f47cc8…` used as the positive control.
* `repro/tools/{relabel,drat-trim,kissat}` — mode-0755 copies, bytes identical to the bundle's.
