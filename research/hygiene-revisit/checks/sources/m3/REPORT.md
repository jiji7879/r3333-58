# D3 — Lean registration coverage (item D, swarm smx59ueb4, member m3)

Authority: a forced rebuild, not `bash build.sh` at HEAD.

## What the shipped build actually does

`lean/build.sh` cds into `lean/`, then, for each line of `order.txt`, compiles
`K58/<m>.lean` only if `K58/<m>.olean` is missing or older than the source.
`Check.lean` **is** the last line of `order.txt` (110 entries, no duplicates), so
the axiom print block is part of the build — when the build runs.

At HEAD (VM clock 2026-12-01 22:33Z) every `.olean` is newer than its source:

    $ cd k58lean && time bash build.sh
    real 0m0.059s     exit 0     stdout 0 bytes

i.e. "build.sh passes" is vacuous here. That is the cache rule working as
documented, not a defect in itself; the defect is citing it as evidence.

## Forced rebuild (the authority)

`k58lean/forced_build.sh` replicates build.sh's loop exactly (order.txt order,
`lean -j1 -o`), but removes each `.olean` first and logs per-module rc and wall
time. Full run:

* 110/110 modules rc=0, total 974.6 s (16m15s wall, 4 cores, Lean 4.33.1 +
  Mathlib from /opt/mathlib).
* `Check` rc=0 in 9.9 s.
* No `error`, no `sorryAx`, no "declaration uses 'sorry'" anywhere in 4.48 MB of
  output; the only warnings are 26 unused-section-variable lints.
* 811 live `#print axioms` lines, 562 distinct names, **all** axiom sets are
  subsets of {propext, Classical.choice, Quot.sound}. No declared axioms exist in
  `lean/K58` (`grep '^axiom'` = 0 hits).
* 0 `#print axioms` occurrences hidden in comments (all 811 lines executed).

Replay: `cd k58lean && bash forced_build.sh 0 log` then
`python3 ../audit_registration.py --tree . --log log --times log.times \
 --baseline ../baseline_unregistered.json`.

## Registration gate (`audit_registration.py`)

G1 all 110 modules built | G2 no error/sorry | G3 standard axiom sets | G4 every
live `#print axioms X` produced output for X | G5 no *new* unregistered public
theorem vs. frozen baseline.  All five PASS on the forced run.

Two traps the gate is built to avoid, both demonstrated by `selftest_gate.py`:

1. **Parser**: `#print axioms` prints names relative to the opens in force
   (`[choice]` for `Classical.choice`, verified with a 4-line probe), and the
   output **wraps** when long. A line-oriented `K58.*` grep undercounts (this
   build: 800 of 811) and mis-reads 6 entries.
2. **Namespace**: 14 registered declarations live at the *root* namespace
   (`targetBase_varsBelow`, `hostBase_satisfiable`, `k58_root_margin`, ...),
   because their files use `open K58` instead of `namespace K58`. A registry
   that enumerates `K58.*` targets only would silently ignore any theorem added
   the same way; the gate resolves each target against the namespace stack and
   fails when a new public theorem appears with no `#print` anywhere (283 such
   exist today, frozen in `baseline_unregistered.json` — that is the honest
   size of "compiled but not axiom-listed", not a defect list).

## The seven warned declarations, current status

| cited name | now | evidence |
|---|---|---|
| `TwoArm` | `K58.TwoArm.lean`, order.txt, imported by Check | `two_arm_restriction`, `coverage_le`, `exact_degree` all print `[propext, Classical.choice, Quot.sound]` |
| `Ticket` | module in order.txt + Check import | its theorems are declared in `namespace K58` (`crit_card_ge_thirty`, `crit_eq_univ`, `uniform_branch_zero_critical`) and registered there |
| `ArmFarBase` | only `results/armfar14/ArmFarBase.lean` | compiles standalone rc=0 (6 prints, standard axioms) but re-declares `K58.interface`, `K58.indep_le_sixteen`, `K58.armFar_le_two`; importing it beside `K58.Interface` cannot compile. Not in any build. (The import-clash itself was **not** executed — source-level fact.) |
| `branch_of_balanced_no_small_arm_sender` | absent from the current tree's declarations (and from every recorded build/Check entry); absence here is not a claim about all history | replacement `K58.arm0_reaches_of_arm_senders_zero` (ArmSender.lean:76) registered at Check.lean:246, standard axioms |
| `uniform_child` | absent from the current tree's declarations (and from every recorded build/Check entry); absence here is not a claim about all history | replacement `K58.TwoArm.exact_degree` (TwoArm.lean:88) registered at Check.lean:113, standard axioms |
| `Blocked` | module in order.txt + Check import | `blocked_set_le_five`, `part_family_le_five` registered, standard axioms |
| `Interface` | module in order.txt + Check import | `interface`, `interface_count`, `indep_le_sixteen` registered, standard axioms |

The two names appear in the current `lean/` tree only inside docstrings
(`K58/SomeSix.lean:2`); no source declares them today. The replacements are
registered names, not aliases of the cited ones.
`known_phantoms.txt` records them; `audit_citations.py` fails if a cited name is
a phantom, if an allowlisted phantom becomes declared, or if a cited name lives
only in an unbuilt module.

## Outside the build path (still true today)

`lean/K58/GapFamilies.lean`, `TicketBudget.lean`, `WallDelimitation.lean` are
tracked, are **not** in `order.txt`, and declare 25 declarations between them
(8 `def`s and 17 theorem/lemma declarations: GapFamilies 12 = 5 def + 6 theorem
+ `mem_nb`, TicketBudget 5 theorems, WallDelimitation 8 = 3 def + 5 theorems).
Each compiles standalone in 2.8–10.1 s with standard axiom sets. 16 of the 17
theorems/lemmas carry a `#print axioms` line; `K58.mem_nb` does not. `results/gap4-2026-11-25/README.md:187` calls `card_nb_le_sixteen`,
`familyB`, `familyC`, `dual_five_bound`, `exact_pattern`, `five_bound`
"machine-checked in Lean"; they are in GapFamilies, so `bash build.sh` never
checks them. The claim is true only if someone runs that file by hand.

## Not done / limits

* The three orphan modules were compiled but not added anywhere: adding them to
  `order.txt` is a tracked change and out of scope here.
* `lean/replay/` (`K58.Replay.frozenCover`) is generated and gitignored; not
  built or audited — `bash build.sh --replay` was not run.
* G5 baselines names, so a moved declaration is fine but a rename is a change to
  review; the 283-name baseline is a snapshot of HEAD, not a claim those
  theorems are wrong.
* "absent" always means absent from the current tree and from the recorded build
  and Check.lean entries; no git history was walked, so no historical universal
  is asserted.
* No proof statement was re-derived by hand: kernel acceptance is the only
  claim made here.
