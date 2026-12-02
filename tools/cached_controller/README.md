# Guarded `K58_wall_campaign/conquer.py`

`conquer.py` is the independently verified guarded controller from item D,
swarm `smx59ueb4` / m2. The original shipped controller had SHA-256 beginning
`61b4d7a2`; this guard has the `f3f47cc8` guarded semantics. It accepts only
`OPEN`, `VERIFIED_SAT` and `VERIFIED_UNSAT` as direct cached statuses. Reuse of a
terminal result requires a semantic proof replay or a checked model; an
unrecognised status is refused rather than returned as a verdict. An `OPEN` hit
is reused only at sufficient cached seconds and with the same backend.

`guard_test.py` covers an unrecognised cached terminal token, valid cached OPEN,
a small real SAT solve, and a terminal report without its proof. Run it from a
scratch working directory because it creates `work/`:

```sh
python3 /path/to/repo/tools/cached_controller/guard_test.py \
  --bundle /path/to/bundled/K58_wall_campaign \
  --controller /path/to/repo/tools/cached_controller \
  --tools-parent /path/to/repository/research/hygiene-revisit/checks/sources/m2/repro/tools
```

This is an explicit tracked adoption of that guarded controller. It does not
rewrite old evidence, alternate bundles, `frontier.py`, `cheap.py`, or other
controllers, and it does not claim those other paths have been upgraded.
The guard governs cached reuse. It preserves the controller's policy choices and
requires the bundle's other modules and installed proof tools to be validated too.
