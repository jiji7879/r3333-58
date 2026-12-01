# m7 — case 1500 residual: certified reduction chain, D-support halving, decomposition minimality, and a measured negative

Scope: case 1500 of the second-sender campaign only. **No new parent exclusion is
claimed. Case 1500 remains OPEN.** No cover count, Lean declaration, Lemma L,
Ramsey statement or global 58-bound is touched. The six proven IDs
(1044, 1047, 1189, 1198, 1281, 1285) and the certified positive-branch increment
are not recounted anywhere below.

This package was produced in `.ultramath/smx51s2by/m7/` and copied here in its
entirety: `work/` contains scripts and JSON, `logs/` checker output, `bin/` the
two checker binaries used. The compressed targets are in `work/cnfgz/`; the
`verify_compressed.sh` entry point regenerates the temporary raw CNFs and
removes them after verification.

---

## 0. Objects and exact identity

| file (`work/`) | sha256 | vars | clauses |
|---|---|---|---|
| `case1500-base.cnf` | `56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e` | 17847 | 169386 |
| `case1500-neg-D2-union-ge3.cnf` | `222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9` | 19254 | 172207 |
| `case1500-pos-D2-union-ge3.cnf` | `4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441` | 19254 | 172256 |
| `case1500-neg46.cnf` | `97349e1bf8b53639b061f9b16d9ba45c84b5400a6b009fd7b07a6fd67f0db30b` | 19254 | 172211 |
| `case1500-neg40.cnf` | `32ae94fd5d50bbcbb0490adf7e691ac38873701afe0121ab767109a387c51b2d` | 19254 | 172469 |

The first three are the recorded objects of
`results/k58-case1500-positive-branch-2026-12-01/` decompressed verbatim
(`gunzip -c`); all three hashes match that directory's recorded identities, so
every statement below is about the exact intended formula. The last two are built
here and are equisatisfiable with the second (section 2).

Checkers: `bin/kissat` 4.0.4, sha256
`b77de62fb1945d2ffab165b1f05e25c9e8ae7fc43de3a4fb8346fc2c9954097f` — the same
binary as in the campaign receipts. `bin/drat-trim`, sha256
`4716575ea135cd3c52a8e3cdd2a60f5d0c994f5757fb14b6217f7ebf657a656b`.

---

## 1. RUP-forced placement literals

The residual is `base + (one clause -P of width 50) + the 2820-clause D layer`,
where `-P = (-p_1 v ... v -p_50)` over the 50 unpinned placement literals of
`placements/1500.json` (index 0).

**Fact.** For `p in {6267, 6315, 6397, 6433}` the formula `base + (-p)` is
refuted by unit propagation alone, so `p` is a RUP consequence of the base (and
therefore of the residual). Measured with three checkers: `up_analyze.py`'s
propagator, the naive fixpoint in `probe.py` (differentially tested, 64/64
probes agree, `python3 probe.py validate`), and `drat-trim`.

Certificate form: since `L` is RUP iff `F + (each literal of L false)` is
unit-refutable, the checked proof is the single empty clause `0` against the
ground formula `F + (-L)`. `certify_rup.py` does this for the four units and for
the clause shortening:

```
drat-trim case1500-neg-D2-union-ge3.cnf + falsifiers, "0", -U -W -I
  -> s VERIFIED   (5/5 lemmas, rc = 0)
```

Records: `work/rup-certificates.json` (`all_RUP: true`), logs
`logs/drat-trim-rup-*.log`.

---

## 2. Certified reduction chain: residual -> `neg46` -> `neg40`

`pipeline.py` alternates two sound steps on the current exact formula `F` until
no new lemma appears:

* **(a) top-level closure.** If unit propagation on `F` already fixes a literal
  `l`, then the unit clause `(l)` is RUP w.r.t. `F`. Every placement literal `p`
  of the current clause that the closure makes true lets `(-p)` be deleted from
  the clause (a subclause is RUP once `(p)` is present).
* **(b) failed-literal probing** over *all* variables: if `F + l` is
  unit-refuted then `(-l)` is RUP and may be added as a unit.

Each lemma added in round `r` is certified against `F_r`, the formula at the
start of the round — a *weaker* premise than the formula it is finally used in,
so the whole chain is valid.

| round | closure | placement literals killed | new probed units | clause width | certificates |
|---|---|---|---|---|---|
| start (`neg46`) | 2499 | — | — | 46 | 4 units + 1 shortening (`certify_rup.py`) |
| 0 | 2499 | 6 (420, 856, 1477, 1679, 2617, 5377) | 72 | 40 | 78 + shortening |
| 1 | 2571 | 0 | 42 | 40 | 42 |
| 2 | 2613 | 0 | 33 | 40 | 33 |
| 3 | 2646 | 0 | 30 | 40 | 30 |
| 4 | 2676 | 0 | 27 | 40 | 27 |
| 5 | 2703 | 0 | 24 | 40 | 24 |
| 6 | 2727 | 0 | 21 | 40 | 21 |
| 7 | 2748 | 0 | 3 | 40 | 3 |
| 8 | 2748 | 0 | 0 | 40 | fixed point |

Totals: **262 unit lemmas + 2 clause shortenings = 264 distinct obligations**,
each discharged by its own ground-formula refutation (section 2b). The count
`259` that appeared in an earlier draft of this report was stage B only and is
wrong as a total.

Measured effect on the exact residual:

| quantity | residual | `neg46` | `neg40` |
|---|---|---|---|
| clauses | 172207 | 172211 | 172469 |
| top-level propagation closure | 2455 | 2499 | 2748 (+293, +11.9%) |
| width of the only non-D clause | 50 | 46 | **40 (-20%)** |
| D-candidate support (after UP) | 28 | 28 | 28 |

**Equisatisfiability, both directions.**

* `neg40 -> residual`: every clause of `residual` is still present in `neg40`
  or is implied by it — the placement clause was only ever *shortened* (a
  subclause implies the longer clause) and only unit clauses were added.
* `residual -> neg40`: the four units and the six closure-killed literals are
  RUP (section 1 and round 0), and after them the shortened clause is RUP
  because assuming all of its literals true falsifies the original width-50
  clause outright. The same argument iterates round by round.

So `neg40` is an exact, strictly stronger restatement of the recorded residual.
It is *not* a new object of record and it is not claimed to be easier.

---

## 2b. Certificate ledger: obligations, certificates, rechecks, duplicates

`work/ledger.py` recomputes this from the round records and the log directory,
asserts the 1:1 map, and writes `work/certificate-ledger.json`. It fails loudly
on any mismatch. Three things are being counted and they must not be conflated:

**(i) Distinct obligations — 264.** A lemma is one obligation: a unit clause, or
one clause shortening. Each is discharged exactly once, by refuting the ground
formula `F_r + (falsifiers)`, whose proof is the single empty clause `0`.

| stage | builder / checker | unit lemmas | shortenings | obligations |
|---|---|---|---|---|
| A: residual -> `neg46` | `build_reduction.py` / `certify_rup.py` | 4 (`6267, 6315, 6397, 6433`) | 1 (width 50 -> 46) | **5** |
| B: `neg46` -> `neg40` | `pipeline.py` | 258 (rounds 0..7: 78+42+33+30+27+24+21+3) | 1 (width 46 -> 40, round 0) | **259** |
| total | | **262** | **2** | **264** |

Round 0's 78 units are the 6 closure-killed literals
(`420, 856, 1477, 1679, 2617, 5377`) plus the 72 probed ones; they are one
obligation each, and the round-0 shortening is a further separate obligation,
which is why round 0 has 79 logs and not 78.

**(ii) No duplicates across stages.** The 262 unit literals have 262 distinct
variables (`ledger.py` asserts this), and none of the 258 stage-B variables
repeats one of the four stage-A units — that is automatic, since stage B's
closure excludes anything already fixed, but it is checked rather than assumed.
The two shortenings are different clauses (widths 46 and 40).

**(iii) Independent rechecks — 2 per obligation, 528 checks.** Every obligation
is checked twice, once by this directory's own propagator and once by
`drat-trim -U -W -I`. That is two checks of one obligation, not two obligations.
`ledger.py` reports them separately.

**Certificate logs: 264 expected, 264 on disk, 264 reporting `s VERIFIED`**, with
exactly one log per obligation and no log without an obligation. Files:
`logs/drat-trim-rup-{unit-<p>,shortened-not-P}.log` (5) and
`logs/drat-trim-chain-r<k>-{u<var>{p,n},shorten}.log` (259).

**Ground formulas are not stored (264 x 4.5 MB would be 1.2 GB); they are
regenerated deterministically** by `certify_rup.py` and `pipeline.py` from the
recorded exact CNF plus the recorded lemma list, and re-checked on every
`verify.sh --full`. The stored evidence is the log plus the CNF/lemma identity.

**One run on disk is not a certificate and must not be counted.**
`logs/drat-trim-neg46-lemmas.log` is from the first attempt at stage A: a single
file of five lemmas fed to drat-trim against the residual. A lemma file with no
empty clause is not a refutation, so drat-trim prints `ERROR: no conflict` and
`s NOT VERIFIED` (rc 1) and **certifies nothing**. It is kept only as a record
of the failed formulation; it was superseded by the five ground-formula
refutations of `certify_rup.py`. `ledger.py` names it explicitly in the
`non_certificate_runs` block.

---

## 3. The D layer is twice the size it needs to be on this base

Unit propagation on the exact residual fixes **11 of the 39** D-candidates
`false` — `v = 16, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29` — confirmed by two
independent propagators (`up_analyze.py` closure and `probe.py q` probing on the
base; `work/up-analysis.json`, `work/probe-q.json`). In that context
`|...| >= 3` over 39 candidates is *exactly* `>= 3` over the other 28.

Re-encoding with **the same dual-Sinz scheme** as the shipped layer
(`sinz_at_most_k` from `results/k58-case1500-positive-branch-2026-12-01/
build_d_union.py`), at-most-(n-3) over the n negated `q`'s:

| support | counter | OR defs | D clauses | fresh vars |
|---|---|---|---|---|
| 39 (shipped) | at-most-36 | 117 | 2820 | 1407 (39 + 1368) |
| 28 (reduced) | at-most-25 | 84 | **1412** | **703 (28 + 675)** |

**-49.9% clauses, -50.0% variables**, with no change of encoding scheme. This
composes with any better counter (e.g. a direct at-least-3 counter over the same
28 literals), so the two reductions multiply rather than compete.

Semantics checked at the *exact* parameters `(n=28, k=25)`, not just in general
(`work/d28_semantics.py`, `work/d28-semantics.json`):

* the shipped encoder's exhaustive test re-run and passing for all 15 pairs with
  `n <= 6, k <= 3`;
* extension direction: the canonical prefix-count state assignment satisfies all
  1328 clauses on 4776 assignments, including **all** `C(28,25) = 3276`
  boundary assignments with exactly 25 true;
* refutation direction: **all** 407 assignments with 26, 27 or 28 true are
  UNSAT, each decided with Kissat 4.0.4.

Note on method: pysat's `Kissat404` **silently ignores** the `assumptions`
argument, which made the first version of this test report 407 false "SAT"
answers. The corrected test passes the falsifying assignment as unit clauses.
This is worth knowing for anyone else scripting pysat here.

---

## 4. A placement-based decomposition of case 1500 cannot be cheap

**Fact (elementary, but it settles the branch strategy).** Let `C` be the
placement clause over a literal set `S`. The assignment "only `p_i` false, every
other `p in S` true" is a model of `C`; any cube containing that assignment must
set `p_i` false and every other `p in S` true; so two different `i` cannot share
a cube. Hence **any cube cover of `C` has at least `|S|` members** — 50 before
this work, 46 for `neg46`, **40 for `neg40`**. Covering `C` (rather than
branching on unrelated variables) is forced: it is the residual's only non-D
clause, and branching elsewhere is just ordinary search again.

**Measured consequence** (`work/decompose.py`, `work/decomposition-measurements.json`):

* of the 46 cubes of `neg46`, **6 are refuted for free** by unit propagation
  (`p = 420, 856, 1477, 1679, 2617, 5377`); of the 50 cubes of the original
  residual only 4 were;
* all **40** surviving cubes survive unit propagation, and depth-1 probing
  inside a cube never closes it; each exposes between 6 and 23 extra probed
  literals, none decisive.

So the split requires **at least 40 independent refutations**, of which the
weakest is essentially the parent itself (surviving unit propagation and depth-1
probing unchanged). This is a statement about the *number of refutations
required*, not a proven wall-time factor: the strongest branches — the ones
carrying a long prefix of placement units — could well be much cheaper than the
parent, and no per-branch timing was measured, so any claim of the form "≥40x
CPU time" would be unsupported. What it does rule out is a cheap cover: there is
no five-branch or ten-branch split of this clause, and no propagation-only
shortcut through it. That, together with the fact that the positive branch needs
50 placement units to become tractable, is why this line was not scaled into a
sweep.

---

## 5. Bounded pilot on the certified-reduced residual (matched, honest negative)

Command, run alone in its shell call, receipt in `work/neg40-receipt.txt`:

```
bin/kissat -q --unsat --factor=false --time=600 case1500-neg40.cnf neg40.drat
```

| quantity | recorded baseline (residual) | this run (`neg40`) |
|---|---|---|
| formula | `case1500-neg-D2-union-ge3.cnf` | `case1500-neg40.cnf` |
| solver / sha | kissat 4.0.4 / `b77de62f...` | same binary |
| flags | `-q --unsat --factor=false --time=600` | identical |
| result | `s UNKNOWN`, rc 0 | `s UNKNOWN`, rc 0 |
| wall | 600 s | 600.00 s |
| peak RSS | not recorded | 35,580 kB |
| proof | none retained | none (the 721,742,049-byte output was a
non-proof and was deleted) |

**Verdict: negative and not attributable in either direction.** The reduced
formula is strictly stronger than the baseline's, so UNKNOWN on it does not
prove the reduction is useless; but it does prove the reduction is not *sufficient*
at a 600 s budget. A genuine speed comparison is impossible from the available
record: the campaign baseline is a single run with no conflict count, and this
run took place at load average 11.44 with six foreign solver processes on the
shared VM. Claiming a speedup or a slowdown from these two numbers would be
exactly the differently-contended comparison the campaign forbids. What is
established is the bound: **262 RUP units (4 + 258) plus a 20%-narrower placement
clause do
not move case 1500 inside 600 s.**

---

## 5b. Reduced positive control: built, equivalent, but not faster here

The certified-UNSAT positive branch is `B50 = base + 50 placement units + D`
(39 candidates, 2820 D clauses, 172256 clauses, 19254 vars). Section 3 says two
of those three parts are oversized, so `build_pos_reduced.py` builds

```
B46 = base + 46 placement units + D layer on the 28 surviving candidates
    = case1500-pos-reduced.cnf, sha256 a38a59b307eeeaca139156dc575ff123d54f143acca469960ced132e8d468eaf
      18550 vars, 170844 clauses  (-1412 clauses, -704 variables)
```

`B46` is equisatisfiable with `B50` (four RUP units dropped; eleven candidates
forced false by unit propagation from the base), so **`B46` is UNSAT by the
equisatisfiability argument, not by a solver run of its own.** The composition
is audited in `work/pos-reduced-record.json` and the counter's exactness at
`(28,25)` is checked in section 3.

Pilot, same binary and flags, run alone in its shell call:

| quantity | shipped `B50` (recorded) | `B46` (this run) |
|---|---|---|
| result | `s UNSAT`, rc 20 | `s UNKNOWN`, rc 0 |
| wall | 504 s | 600.00 s |
| peak RSS | not recorded | 34,600 kB |
| load average | not recorded | 9.07, six foreign solver processes |

**Verdict: honest negative, and a warning.** This is not evidence that `B46` is
harder — the shipped run had a quiet machine and this one did not, so the two
numbers are not comparable and no speed claim is made either way. But it does
establish the practically important point that **halving the D layer is not
automatically a search win**: the dual-Sinz at-most-25 over 28 negated `q`'s is a
*different* propagation network from at-most-36 over 39, and its smaller size
buys nothing that shows up inside 600 s. Anyone optimising the D layer (the
registered encoding direction) should measure the *positive control* under
matched contention before claiming a win, and should expect the counter's
propagation behaviour, not its clause count, to be the deciding factor. A
1,412-clause saving on a 172k-clause formula is 0.8%.

---

1. **The hard core of case 1500 is `base and D`, not the placement
   disjunction.** The positive branch closed in 504 s because 50 placement units
   are 50 units of information. The negative branch's only difference from the
   parent is one clause, and section 4 shows that clause needs at least 40
   independent refutations and has no propagation shortcut. Effort spent on placement splits will not close this parent.
2. **The shipped D layer is 50% oversized for this base.** 11 of 39 candidates
   are dead by unit propagation alone. Any future encoding work should derive
   the *support* from the exact row+47 units first, then choose a counter; that
   halves the layer independently of the counter design.
3. **The certified positive benchmark is itself oversized — but smaller is not
   faster.** Four of its 50 placement units (`6267, 6315, 6397, 6433`) are RUP
   consequences of the base, so `base + 46 units + D` is an equivalent, strictly
   smaller positive control and `case1500-pos-reduced.cnf` (170844 clauses,
   18550 vars, -0.8% clauses) is smaller still. A 600 s pilot on it returned
   UNKNOWN where the shipped branch closed in 504 s on a quiet machine; with a
   load of 9 that comparison is void, but it is enough to rule out any claim
   that shrinking the D layer speeds this search up. Measure before believing.
4. **Propagation-only preprocessing of this residual saturates quickly.** Eight
   rounds of closure + full failed-literal probing over all 19254 variables
   yield 258 units (262 with stage A) and stop. The residual is not propagation-limited, which is
   consistent with 600 s of Kissat failing on it.

---

## 7. Reproduce

```
cd .ultramath/smx51s2by/m7/work
python3 up_analyze.py --cubes      # closure and per-cube propagation
python3 probe.py validate          # 64/64 differential probes, must print VALIDATED
python3 probe.py q                 # the 11 dead D-candidates
python3 certify_rup.py             # 5/5 drat-trim  s VERIFIED
python3 build_reduction.py         # writes case1500-neg46.cnf
python3 decompose.py               # cube cover and per-cube measurements
python3 pipeline.py                # ~4.5 min, writes case1500-neg40.cnf + 259 logs
python3 ledger.py                  # 264 obligations / 264 certificates / 0 duplicates
python3 d28_semantics.py           # exact (28,25) semantics, both directions
../verify.sh                       # hashes, ledger, recorded verdicts
../verify.sh --full                # and regenerate everything
```

`pipeline.py` is deterministic; rerunning it must reproduce
`case1500-neg40.cnf` sha `32ae94fd5d50bbcbb0490adf7e691ac38873701afe0121ab767109a387c51b2d`.

**Superseded prototypes, not part of the record.** `fixpoint.py` and
`fixpoint2.py` are earlier attempts at stage B (probing restricted to the colour
and `q` variables, and a KEEP-shrinking rule that ignored literals already fixed
at top level). Their outputs `fixpoint.json`, `fixpoint2.json` and
`fixpoint2-additions.json` describe *incomplete* runs and must not be quoted;
`fixpoint2.py` also aborts on its own consistency assert. The authoritative
stage-B record is `pipeline.py` -> `neg40-record.json` -> `certificate-ledger.json`.
They are kept only so the route is auditable.

## 8. What this does not do

* It does not exclude case 1500, or any other parent. `neg40` UNKNOWN at 600 s.
* It does not change the 65,796 second-sender exclusion union, the 28,732
  effective cases, the 8,055 open hard parents, or the 101,594/11,585 frozen
  cover.
* It does not touch Lean, Lemma D declarations, the marking lemma or Lemma L.
* It does not claim any speedup: the only timed comparison available is
  confounded by contention and is reported as inconclusive.
