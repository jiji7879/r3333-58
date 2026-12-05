# Cap-seven reproduction kit: intake and replay status (2026-12-05)

## What is present

From `attachments/session-43ss/K58_cap7_reproduction_kit.zip`, the unpacked
`K58_cap7_reproduction_kit/` contains a 24-stage manifest, `run_all.sh`, and an
independent chart checker. The 24 evidence archives themselves are **not**
inside the attached ZIP. The companion report is untrusted-source evidence
until independently replayed, not an automatically accepted proof chain.

The report's currently reported campaign totals are 538/990 recorded closed
anchor-type pairs and 803,955/980,100 excluded assignments. Those are source
status figures, **not recalculated here**. 980100 - 803955 = 176145 and
990 - 538 = 452, consistent with the report's open totals.

## An actually completed replay here

Command (from this directory):

```sh
cd K58_cap7_reproduction_kit
PYTHONDONTWRITEBYTECODE=1 env -u PYTHONSAFEPATH python3 independent/check_templates.py
```

See `K58_cap7_reproduction_kit/check_templates.log`. All checks passed:
44 rooted templates (8 U/36 T) from 840 records; the expected orbit
multiplicities; unique good K16 completions; U signatures 0 and the 14/14/8 T
split; the expected maximum common rooted subsets; the 120/24 two-spoke
values; and 479644 five-site identifications. This supports the independent
chart statements only. `--triples` was not run and neither the historical
packages nor their DRAT certificates were re-read or revalidated here.

## Exact blocker to the requested traded-anchor replay

The needed archive is:

    K58_cap7_traded_anchor_theorem.zip
    bytes: 49780267
    SHA-256: 78db9616f1d1101ec4ae94d7d0a6e2220177e0e2146898210519fcec9afd701d

No file of that size exists in the current attachments, results, research,
.scratch or .ultramath trees. The manifest supplies no download URL. A search
for the package's exact name produced no matching evidence archive. Nothing
was downloaded, no solver was run, and no step-13 replay started.

The step-13 command in its supplied `src/` package is:

```sh
python3 src/verify.py --workers 4 \
  --predecessor ../K58_cap7_seven_marks_68_72.zip \
  --shared-site ../K58_cap7_shared_site_and_63_maps.zip
```

Required for that command are the archive above, plus its two direct prerequisites:

* `K58_cap7_seven_marks_68_72.zip`, SHA-256
  `21407289da54ebbeeaa329a436b2b4737d5dc857798b01639ea58839ecd885b7`;
* `K58_cap7_shared_site_and_63_maps.zip`, SHA-256
  `c94c6de91311660a99ec64f54ef68532d008fe139c9038f2cdca9bc93baaf526`.

The manifest pins all of their bytes and hashes. The supplied `run_all.sh`
exists hashes before replay, so a filename-prefix-only package will not do.
The three archives, all 24 archives, or an actual source distribution URL are
the needed next input. Per user preference, archives belong in the
conversation rather than in a published repository.

## Verification boundaries

* The supplied manifest's `status_here` labels describe the source's own
  historical replays. They are not restated here as my verification.
* `run_all.sh` invokes each package's own replay. Even a completed replay
  certifies only its specified gate artifacts, queues and inputs; it does not,
  by itself, prove the project inputs or the remaining mathematical transfer.
* Whole-anchor-pair stages 22--24 additionally assume completeness of the
  115-template good-K14 catalogue; the private-cut theorems do not.
* The earlier local-union-28 and pointwise local-codegree-70 statements remain
  withdrawn. Generic S_h chart intersections are at most 5, with equality to 5
  only for a saturated mark pair.
* The mixed collar reports resolve local feasibility only, not mixed global
  anchor types, cap seven or R(3,3,3,3) <= 58. The overall cap-seven task and
  the Ramsey bound are unchanged here.
