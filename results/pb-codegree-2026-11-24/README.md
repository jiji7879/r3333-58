# Singleton perfect balance: the codegree-14 cases on K58

Session of 2026-11-24, from the incoming handoff
`attachments/see-what-you-can-yel5/K58_PB_parallel_handoff.md` (David Lai's
project), plus swarm `smwu1nsf3`.

> **`R_4(3) in [51,62]` has not moved.** Closing all four cases below gives
> "max red codegree <= 13" only inside the singleton-perfect-balance branch, and
> that branch still has the 25 overlap-13 alignments and the lower strata behind
> it. **All four cases are open. An earlier claim in this file that half of them
> was closed was an encoding artefact and is retracted below.**

## The claim and the reduction

Call a colour *critical* at a vertex of a 4-colouring of `K58` if its degree there
is 15 or 16. "Singleton perfect balance" = red is the unique critical colour at
every vertex: red degree in {15,16}, blue/green/yellow at most 14. The claim is
that the maximum red codegree is at most 13.

If a pair `u,v` attains 14 common red neighbours with `uv` blue, the handoff
reduces the case to four pinned 20-vertex structures (two private labels each
side, 14 shared sites, two roots) times `t in {1,...,5}` for the 38 outside
sites: 20 children. Instance specification and the encoder are `tools/pb/`.

**Audited** (`smwu1nsf3/m5`, accepted): both roots are forced to degree table
(16,13,14,14) by an equality-case argument that needs only `R(3,3)=6` — inside
`v`'s 13-site blue arm, `u` has at most 5 green and 5 yellow neighbours, red *is*
allowed there, so `b_v - 1 <= (r_u - 14) + 5 + 5 <= 12` while `b_v >= 13`. All
four opposite spokes are then blue. The cell table, `0 <= t <= 5` and the
impossibility of `t = 0` are confirmed. Unmatched private edges have exactly the
two advertised colours in all four rows. What the audit **cannot** check here is
the handoff's own census — "exactly four surviving 14-overlap alignments" — since
the companion archive and `check_common.py` were not supplied. That remains an
explicit premise.

## The lever: nine footprints

A shared site `z` has its only fixed red neighbours at `u,v`, so its red chart is
a triangle-free 3-coloured `K15` or `K16` containing the blue edge `uv`. Two
independent routes give the same answer:

* Kalbfleisch-Stanton 1968 p.19 (two `K16` colourings), Zbl 0164.24702,
  J. Comb. Theory 5, 9-20, DOI 10.1016/S0021-9800(68)80024-9, and Heinrich 1977
  Theorem 2, Zbl 0382.05025, J. Austral. Math. Soc. Ser. A 24, 465-495, DOI
  10.1017/S1446788700020838 (exactly two `K15` colourings, each a `K16`
  colouring with one vertex deleted) - both records checked in zbMATH Open on
  2026-11-24: the papers exist at the cited volume and pages, and Heinrich's
  Theorem 2 is the statement used; with the verified fact that every blue edge
  of either `K16` template has the same footprint (`tools/pb/footprint.py`), the
  footprints are the full table and the full table minus one unit in one of the
  8 positive cells.
* `smwu1nsf3/m6` and `m8`, classification-free: enumerate the 60 (order 16) and
  432 (order 15) count matrices obeying the total and Heinrich's per-vertex
  degrees {5,5,5} / {4,5,5}; 449 die arithmetically, 34 fall to replayed DRAT,
  9 survive charts. `m6/check_footprints.py` replays in this repository.

    FULL = [[0,2,2],
            [2,2,1],
            [2,1,2]]      (rows: colour to u, columns: colour to v)

so a shared site has two red neighbours in each of the four mixed 5-cells and in
`GG`, `YY`, one in `GY`, `YG`, and none in `BB` — or that with one unit removed.

## RETRACTED: the "all 14 shared sites have red degree 16" half

**This section previously claimed 40 of 40 UNSAT with replayed proofs, and that
claim is void.** `smwu1nsf3/m8` found it and I reproduced it.

The `d16` gadget in `tools/pb/encode.py` as committed at `0b1dd92` built its two
guarded literals as

    g <-> (red or not d16)      then "at least 16 of g"    (correct)
    h <-> (red and d16)         then "at most 15 of h"      (WRONG)

With the `--all16` unit forcing `d16` true, `h` collapses to `red` and the second
cardinality becomes `red <= 15` while the first is `red >= 16`. Every all-16
instance was unsatisfiable by construction, for the trivial reason, and the
"0.9 s, degree laws alone, 1514-clause core" observation came from the same
gadget. The DRAT proofs verified against the CNFs they were given; the CNFs did
not encode the intended problem. This is the gate/artefact failure the campaign
notes warn about, committed by me.

Corrected measurement, with **no gadget at all** - "each of the 14 shared sites
has red degree >= 16" written as a plain `at-least-16` cardinality over that
site's red literals (`.scratch/pb/direct16.py`, 600 s cap):

| laws kept | result |
| --- | --- |
| (L1),(L3) degree laws | **SAT, 2.4 s** |
| (L1),(L2),(L3) | undecided at 600 s |
| (L1)-(L4) | undecided at 600 s |

So the all-16 hypothesis is *consistent* with the degree laws, and it does not
make the child decidable either. **Nothing is closed in this line.** The ledger
[all16-ledger.tsv](all16-ledger.tsv) is retained only as a record of the broken
run and must not be cited as a certificate; every row of it is void.

The lesson, recorded because it cost a session: a cardinality gadget with a
guard literal must be tested in *both* polarities. `--all16 --fp15` was SAT-free
and `--strength 0 --fp15` was SAT, and neither caught it, because the bug lived
in the guard that only fires under `--all16 --no-footprint`.

## What is open

Everything. The "all 16" half is retracted above, so there is no closed half and
no complement to it; the degree-15 sub-case was never more open than the rest.
`tools/pb/encode.py --strength 3 --fp15` is the complete child (all nine
footprints wired in, no case split), and it is undecided: Kissat 4.0.4 at 900 s
and then 3000 s, CaDiCaL 195 in parallel. Sanity ladder for that encoding:
`--strength 0 --fp15` SAT, `--strength 1 --fp15` SAT (1.7 s), full undecided.

Two things learned about the search, both measured. (a) The footprint clauses are
*expensive*: `--all16 --fp15` did not finish in 600 s while `--all16` without
them closes in 20 s, so the nine-footprint block buys pruning at a large cost in
auxiliary variables. (b) The degree-15 sites cannot be isolated by counting:
under the degree laws plus the footprints, every one of the 14 shared sites can
individually be the degree-15 one (14/14 SAT, 4-7 s each), and so can every
sampled pair (6/6 pairs SAT). So there is no cheap "at most one" split; a host
with several degree-15 shared sites is not excluded at the degree level.

**Dead route, so it is not retried.** The repeated-pentagon triple cannot give a
codegree contradiction: for a yellow pair `a,b` in a mixed cell and three shared
sites using it, the three charts share `{u,v,a,b}` with fixed colours, and
enumerating all 35 triples of full-chart word families gives a maximum of 7
disjoint forced-red slot triangles (`smwu1nsf3/m6` f6). That yields only
`max codeg(z_i,z_j) >= 7` against the 15 needed. The prior
`.scratch/K58_repeated_pentagon_codegree` argument is a different profile and
does not transfer.

`smwu1nsf3/m6` additionally emits a sound covering split: 1,128 branch graphs,
5,640 strengthened branches over the 20 children, audited independently
(`check_cover.py`: every one of the 29,120 raw block/triple choices mapped,
multiplicities `2*(triple orbit size)`, symmetries checked against the pins).
No branch is decided. That is the remaining obligation.

## A false SAT already appeared once

`smwu1nsf3/m4` caught a `s SATISFIABLE` log in another member's directory whose
model decodes to a monochromatic green triangle on physical vertices (0,1,40):
the command had solved a different scratch CNF from the one it advertised, with
the triangle clause `-6 -162 -394` missing (257,556 variables instead of
1,092,138). So a SAT claim in this line must carry the CNF hash it was actually
solved from, and the matrix must pass `tools/pb/check_matrix.py`. Two of the
five reduced `TT_d12` CNFs were meanwhile reproduced byte-identically by an
independent rebuild (`m4` f31), which is the kind of cross-check worth keeping.

## Traps hit while building this (both produced a false 0.2 s UNSAT)

1. Auxiliary variables allocated from `4*C(58,2)+4` while the edge variables run
   to 13224: every cardinality encoding overwrote edge variables.
2. In the footprint block, cell *vertices* passed where edge literals belong, so
   the instance was UNSAT with only (L1) and the pins.

Any CNF from this line must have its header above 13224 and must be SAT at
`--strength 0 --fp15`. Both are now asserted in `tools/pb/NOTES.md`.

## Handover: how to finish this

Reproduce everything from the repo root:

```bash
python3 tools/pb/footprint.py                      # the footprint of one blue edge, both templates
python3 tools/pb/encode.py TT_d02 3 x.cnf --strength 3 --fp15   # the complete open child
python3 tools/pb/encode.py TT_d02 3 y.cnf --strength 1 --all16 --no-footprint  # the closed half
python3 tools/pb/sweep_all16.py .scratch/pb/all16  # 40 instances, ~36 min on 4 cores
python3 tools/pb/check_matrix.py ROW T MATRIX.txt  # any claimed host, from the definition
```

Sizes, so the next person does not have to measure them again: 58 vertices, 1387
free 4-way edge variables, 2,406,235 clauses and 1,092,138 variables at
`--strength 3 --fp15`. Kissat 4.0.4: undecided at 900 s, at 3000 s (530 MB of DRAT emitted before the
cap, so no closure was near), and with `--sat --seed=2` and `--sat --seed=7` at
1500 s each; CaDiCaL 195: undecided at 45 min. The incomplete proof traces were
deleted - a timed-out DRAT is not evidence of anything. The machine was
shared with six other solver processes throughout, so those are lower bounds on
wall time, not measurements of difficulty.

Four concrete routes, in the order I would take them.

1. ~~**Cut (L4) out of the search** and put it back by CEGAR.~~ **Tried, and it
   does not work: the hardness is in (L2), not (L4).** `tools/pb/cegar.py` solves
   the child with (L1)-(L3) only, reads the red neighbourhoods out of the model
   and adds blocking clauses for the pairs that actually exceed 14. Its very
   first solve - 627,935 clauses, 257,556 variables, no codegree constraints at
   all - did not finish in 900 s. Measured ladder on the same child:

   | laws kept | result |
   | --- | --- |
   | (L1),(L3): degree laws + footprints | SAT, 1.7 s |
   | (L1),(L2),(L3): + triangle-freeness | **undecided at 900 s** |
   | (L1)-(L4) | undecided at 3000 s |

   So the mixed case is hard because it asks for a triangle-free 4-colouring of
   the 38 free vertices under near-regular degrees - the original problem in
   miniature - and not because of the codegree constraints. Any future attempt
   should attack (L2) directly, or find a structural reason why (L2) cannot hold
   with a degree-15 shared site.
2. **Cube on the five-cells.** At the start the only couplings between the 14
   shared sites are the outside vertices themselves, so the 8 cells' reduced-cell
   selectors interact weakly. A cube over the four mixed cells' choices is
   9^4 = 6561 nodes, each pinning four sites exactly; a portfolio on those nodes
   is the natural parallelisation and is what a machine larger than this one
   should run.
3. **Try to prove that no shared site has red degree 15.** That would close all
   four rows at once, since the other half is done. It cannot be arithmetic: the
   degree laws plus the nine footprints admit every single shared site at degree
   15 (14 of 14 SAT) and every sampled pair (6 of 6 SAT), so any such proof must
   use (L2) or (L4) essentially.
*Correction (2026-12-01):* the 14/14 runs supporting item 3 force `d16`
   false, so their footprint clauses are vacuous: they measure **degree laws alone**,
   not the repaired footprint-strengthened formula. The weaker counting conclusion
   survives, but “it cannot be arithmetic” is not thereby proved. Entry-by-entry
   defect exposure and a complete re-derivation are in `research/c-evidence-revisit/notes.md`.

4. **Look at the `GG` and `YY` cells first.** They are the largest (9 - t, up to
   8 vertices) and the least constrained: internally 3-coloured, so no cell
   size is forced the way it is for the four mixed cells. If any sound rigidity
   is available in this instance it is most likely there.

## The root degree lemma is kernel-checked

`lean/K58/PBRoot.lean` proves `K58.pb_root_blue_degree`: over `Fin 58`, for a
symmetric 4-colouring of `K58` with no monochromatic triangle, if `u v` is blue
with exactly 14 common red neighbours, every red degree is at most 16, every
other colour degree at most 14 and `v` has red degree at least 15, then
`deg v 0 = 13` and `deg u 3 = 16`. It imports the campaign's own `K58.Basic`, so
`EdgeCol`, `TriangleFree` and `deg` are the repository's definitions rather than
restatements. `#print axioms` on the theorem and on both helper lemmas
(`pb_two_colour_card_le_five`, which is `R(3,3) <= 6`, and
`pb_card_le_five_of_avoids`) gives exactly
`[propext, Classical.choice, Quot.sound]`; there is no `sorry` and no
`native_decide`. Registered in `lean/order.txt` and `lean/K58/Check.lean`, and
`research/r3333-58/ledger.md` #43 records that check against #33.

## What is external and stays external

* The two `K16`/`K15` classifications (Kalbfleisch-Stanton 1968 p.19, Heinrich
  1977 Theorem 2) - or, in place of them, the classification-free enumeration
  that `smwu1nsf3/m6` and `m8` both carried out and that replays in this repo.
* The handoff's own alignment census: exactly four surviving 14-overlap
  alignments out of its 69,523-row catalogue. The companion archive and
  `check_common.py` were **not** supplied, so nothing here can check it, and the
  four-row reduction is conditional on it.
* That `max codegree <= 13` is what the branch actually needs, and that the
  branch closes R(3,3,3,3) <= 58 - neither is touched by this work.
