# Shape-555 twin action against the EXACT solver formula: invariant physically, not with the auxiliary machinery

Member m3, swarm `smx54v3b8`, direction d2 (D4 of the brief: "placement-orbit quotient on shape-555").
Date of run: this session. No Ramsey bound and no ledger row is claimed. No UNSAT verdict is
claimed anywhere in this file; there is no SAT-solver run here at all.

**One-paragraph verdict.** The placement quotient of
`results/k58-shape555-placement-census-2026-11-30` is *sound for the physical part of the exact
formula and unsound for the formula as shipped*. Concretely: the sub-formula of `capped.cnf` made of
every clause with all `|literal| <= 6612` (135,966 clauses) is **exactly** invariant, as a clause
multiset, under the twin transpositions that generate `S(TC) x S(TD)`; the case unit clauses of all
1,024 cases are invariant under their own twin group; per-placement orbit receipts check out on 7
cases (1,207 receipts). But the 92,295 clauses of `capped.cnf` that mention an auxiliary variable are
**not** invariant: 3,857 clauses have no image under `q = (35 36)` with the only defensible action on
auxiliary variables (identity). And this is not an artefact of choosing identity: a decidable
*necessary* condition on any action `alpha` on the auxiliary variables already fails, so **no**
permutation of the auxiliary variables makes a twin transposition a symmetry of `capped.cnf`. This
closes the item "Not checked: invariance of auxiliary clauses under twin swaps (edge-only clauses
were checked)" of `K58-row-handoff/HANDOFF.md` §7 — the answer is that it fails — and it independently
justifies the campaign's decision to drop the auxiliary threshold machinery from the closing test bed.

Exact formulas used (sha256, both files are tracked repo files and were not modified):

    9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71  .../formulas/row.cnf
    2b1ebcee0d7b9a6aa152effa71667dc41f6348d2b6d349433135eefe55eb5cc1  .../formulas/capped.cnf

---

## 1. The objects

Vertices and variables are the `K58-row-handoff` convention: edges are indexed in
`itertools.combinations(range(58),2)` order (1,653 edges), the variable for "edge `i` has colour `c`"
is `4*i+1+c`, so `1..6612` are the *physical* variables and everything above is auxiliary. Classes:
`A0=1..15`, `B1=16..29`, `C2=30..43`, `D3=44..57`; specials `SC=30..34`, `SD=44..48`; twins
`TC=35..43`, `TD=49..57`.

Shape-555 block (reconstructed here and verified against `count555.jsonl`, 0 mismatches over all
1,024 cases): the marked vertex's class-0 colour-1 set is fixed, `A17={1,3,6,7,12}`; a case is the
pair `(c,d)` with `c = (j specials of SC) + (the first 5-j values of TC)`, `j=0..5`, and `d` the same
over `(SD,TD)`; `32 x 32 = 1024` cases, `case = 1024 + 32*i(c) + i(d)`. In `N1(17)` (16 vertices)
the twins are `c ∩ TC` and `d ∩ TD`, the twin group is the **product** `T = S(c∩TC) x S(d∩TD)`
order `|c∩TC|! * |d∩TD|!`, and the case's own unit clauses are `var(17,y,1)` positive for
`y ∈ A17 ∪ c ∪ d` and negative for `y ∈ (A0 ∪ C2 ∪ D3) \ (A17 ∪ c ∪ d)`.

Reconstruction checks (`block555_units.py`):

* every `C`/`D` matches `count555.jsonl` field for field: 1024/1024, 0 mismatches;
* cases with `|T| = 1`: **36**, matching Corollary A2 of the census;
* `|T|` histogram `{1:36, 2:120, 4:100, 6:120, 12:200, 24:60, 36:100, 48:100, 120:12, 144:100,
  240:20, 576:25, 720:20, 2880:10, 14400:1}`;
* orbits per case `= placements/|T|` sums to **1120** with histogram `1:960, 2:41, 3:16, 4:6, 6:1`,
  reproducing Theorem A of the census from `count555.jsonl`.

## 2. Positive result: the physical formula and the case units are twin-invariant

`twin_invariance.py` builds, for a vertex permutation `q` of `0..57`, the induced literal map
`4*EI(u,v)+1+c -> 4*EI(q u, q v)+1+c` and compares **clause multisets** (canonicalised by sorting
literals) of the whole sub-formula.

    q           formula       clauses   clauses with no image   multiset equal
    (35 36)     row.cnf       135308    0                       true
    (35 36)     capped.cnf    135966    0                       true
    (36 37)     row.cnf       135308    0                       true
    (36 37)     capped.cnf    135966    0                       true
    (49 50)     row.cnf       135308    0                       true
    (49 50)     capped.cnf    135966    0                       true
    (50 51)     row.cnf       135308    0                       true
    (50 51)     capped.cnf    135966    0                       true
    (35 43)(49 57)  row.cnf   135308    0                       true
    (35 43)(49 57)  capped.cnf 135966  0                       true

where "formula" is the physical part `{C : all |l| <= 6612 for l in C}`. `(35 36),(36 37)` generate
`S(TC)` and `(49 50),(50 51)` generate `S(TD)`; multiplicities (not just membership) match, and
`Aut` of a multiset is closed under composition, so the physical part is invariant under all of
`S(TC) x S(TD)`, hence under every `T(case)`.

Two further runs of the same test, both used below:

* the row's *class-1* twins `B1 = 17..29` are also physical automorphisms: `(17 18)` and `(18 19)`
  give 0 clauses with no image (row.cnf: 135,308; capped.cnf: 135,966; multiset equal);
* the *specials* are not, and this is the sensitivity control the audit needs: `q = (30 31)` already
  fails on the physical part — 20 unit clauses and 72 length-5 clauses of `capped.cnf` have no image
  (`(780,) -> (784,)`, `780` = edge `(1,30)` colour 3). So the physical formula genuinely
  distinguishes `SC` from `TC`, the test detects asymmetry when it is there, and "twins are
  interchangeable" is a real (not vacuous) property of `TC` and `TD`.

`block555_units.py` then checks the case units for all 1,024 cases against every generator of the
case's own twin group (adjacent transpositions inside `c∩TC` and inside `d∩TD`, acting on the edges
`(17,y)` with `x<y` canonical order): **0 violations in 3,136 generator applications**.

Consequence, and this is the whole positive content: for the physical formula
`Phi_phys = capped.cnf|physical + case units`, every element of `T(case)` is a genuine automorphism.
Therefore, *for that formula*, "solve one representative per twin-orbit of placements and transfer
UNSAT to the parent" is a sound argument, and so is any static lex order over `T(case)`.

## 3. Negative result: no action on the auxiliary variables repairs the symmetry

With identity on the auxiliary variables (the only action justified by the bundle: `HANDOFF.md` §2.4
says the semantics of the 34,031 auxiliary clauses is undocumented), the clause-multiset test fails:

    q        row.cnf ALL (169339)      capped.cnf ALL (228261)
    (35 36)  744 clauses no image      3857 clauses no image
    (36 37)  744                        3872
    (49 50)  476                        3589
    (50 51)  420                        3548
    (35 43)(49 57)  1024                5656

every failing clause contains an auxiliary variable. First witness,
`(-6613, 361, -6638, 6640) -> (-6613, 365, -6638, 6640)`; `361` is edge `(1,35)` colour 0 and `365`
is edge `(1,36)` colour 0, so the auxiliary code 6613 is paired with a literal naming a *specific
twin*, and the family is not closed under the swap. `capped.cnf - row.cnf` as multisets is 58,922
clause occurrences (58,832 distinct), of which 3,113 (TC) / 3,113 (TD) fail — the "colour pivot +
pentagon cuts + root caps" additions are exactly where the twin dependence sits.

**The obstruction survives any auxiliary action.** `twin_aux_obstruction.py` uses the relaxation

    R(z) = multiset over clauses C containing literal z of (sign of z in C,
           sorted tuple of the physical literals of C)

which drops the other auxiliary literals, hence is *necessary*: if `(q,alpha)` is a symmetry of the
clause multiset then `R(alpha z) = q(R z)` for every auxiliary `z` (the clause map `C -> alpha C` is a
multiset bijection from clauses through `z` onto clauses through `alpha z`, and it carries the sign of
`z` to the sign of `alpha z` and physical literals by `q`). Hence a `z` with `q(R z)` equal to no
`R(z')` kills every `alpha` at once.

    formula     aux vars occurring   distinct profiles   z with no image under q
    row.cnf (35 36)     11235              3528               1116
    row.cnf (36 37)     11235              3528               1116
    row.cnf (49 50)     11235              3528                700
    row.cnf (50 51)     11235              3528                616
    capped.cnf (35 36)  38915             16651               3411
    capped.cnf (36 37)  38915             16651               3426
    capped.cnf (49 50)  38915             16651               2995
    capped.cnf (50 51)  38915             16651               2926

Exact witness (`twin_audit_checks.py`, no hashes involved): in `row.cnf`, auxiliary variable 6637 has

    R(6637) = ((-1,()), (-1,(361,)), (1,()), (1,(337,)))

with 361 = `(1,35)` colour 0, 337 = `(1,29)` colour 0, and under `q=(35 36)` the image
`((-1,()), (-1,(365,)), (1,()), (1,(341,)))` is not the profile of any auxiliary variable
(21 auxiliary variables mention literal 365 somewhere; none with that profile). Also exact: the
profile class of 6637 is `{6637, 6666, 6686, 6706, 6726, 6746, 6766, 6786}` and none of those maps to
a profile that exists.

Rigour controls for the relaxation (same script): the identity permutation gives 0 obstructions on
`row.cnf` (the test is not degenerate); a hand-built formula whose auxiliary variables are one per
edge with clauses `(-z_e or p_{e,c})` — which *is* symmetric once `alpha` moves `z_e` with `e` —
gives 0 obstructions, i.e. the test does not fire on a genuinely symmetric formula; the labelled-hash
version in `twin_aux_obstruction.py` can only under-report (a hash collision would hide an
obstruction), so the failure counts there are lower bounds; the witnesses quoted above were re-derived
with direct tuple comparison.

## 4. Per-placement orbit receipts

`orbit_receipts.py` uses the unmodified census `enumset.py` to enumerate the **complete** placement
list of a case, then for every placement `psi` emits a receipt: `sha256-16` of `psi`, the twin
permutation `tau` carrying `psi` to its orbit representative (only the non-fixed points are written),
the representative's hash, and three independent re-checks — `tau` stabilises every pinned edge colour
of the case, `tau.psi` is in the placement list, and every image satisfies the pins. Orbits are
counted twice, by union-find over the explicit group action and by `placements/|T|`.

    case  placements  |T|   orbits(UF)  orbits(placements/|T|)  orbit sizes   pins  closed  kept
    2047          1      1        1              1              [1]           ok    ok      ok
    1500          6      6        1              1              [6]           ok    ok      ok
    1200         48     48        1              1              [48]          ok    ok      ok
    1100        144    144        1              1              [144]         ok    ok      ok
    1078         96     48        2              2              [48,48]       ok    ok      ok
    1046        480    240        2              2              [240,240]     ok    ok      ok
    1069        432    144        3              3              [144,144,144] ok    ok      ok

1,207 receipts in `orbit_receipts.json`, regenerable byte for byte. All orbits are full-size, which is
Lemma B (freeness) seen directly. Note the two traps this catches: the twin group must be the
**product** `S(c∩TC) x S(d∩TD)` (permuting the union gives `4! = 24` instead of `3!·1! = 6` and
breaks the orbit count on case 1500), and `count.core_pattern` keys are *positions* in `v17` with
colours in the K16 labels `0,1,2`, while a placement uses the K58 colours `0,2,3` under the palette
map `1->2, 2->3`; comparing them without those two conversions makes every pin look violated.

## 5. What this establishes, and what it does not

Established (all by direct computation in this directory, re-runnable):

1. The physical part of `capped.cnf` (and of `row.cnf`) is exactly invariant under the full twin group
   `S(TC) x S(TD)`; every case's unit set is invariant under its own `T`; so the placement quotient
   and static lex are sound **for the physical formula** `Phi_phys`.
2. **No** action on the auxiliary variables makes a twin transposition a symmetry of `capped.cnf`.
   Therefore the placement quotient is **not** transferable to `capped.cnf` as shipped. The same
   applies, mutatis mutandis, to the twin symmetry breaking already present in `color-final.cnf`:
   that file is `capped.cnf` plus 6,020 clauses with **no** deletions (`capped.cnf` 228,261 ->
   `color-final.cnf` 234,281; 5,852 of the 6,020 mention an auxiliary variable, 168 are purely
   physical), and the ordering clauses it adds (e.g. `(-293,-290)` = "if `(1,18)` is colour 0 do not
   make `(1,17)` colour 0") presuppose that the ordered twins are a symmetry group of the formula they
   are added to. For the `B1` twins this is true physically (0 failures for `(17 18)`, `(18 19)`) and
   false with the auxiliary part (3,035 / 3,065 clauses of `row.cnf` have no image; 5,138 / 5,486 of
   `capped.cnf`). So that symmetry breaking is sound for the physical formula and unjustified for the
   formula as shipped, exactly like the placement quotient.
3. The orbit bookkeeping of the census reproduces exactly: 1,024 cases, `|T|` histogram, 1,120 orbits,
   36 single-orbit cases; and per-placement receipts now exist.

Not established here, stated so nobody reads more into it:

* **No timing, no decisions, no UNSAT.** This file contains no solver run. No statement is made about
  whether the physical placement quotient shortens anything; the census's own single test (case 2047
  plus its unique placement's 47 units, not refuted in 170 s) is the only timing on record and it is
  a timing, not evidence.
* The placement census itself is used, not re-proved: the K16 completeness input, the count identity
  and Lemma B are the census's, and the 132 catalogue-free cross-checks are theirs. My reconstruction
  reproduces their per-case `C`/`D` and their orbit totals, which is a consistency check, not a proof
  of K16 completeness.
* "Sound quotient" above means: *given* that the placement set is complete and that the parent is
  `Phi_phys`, UNSAT on one representative per orbit transfers. The completeness of the placement list
  is the certified-K16 statement, and it is an input here.
* The relaxation of §3 rules out auxiliary actions only through the necessary condition `R(alpha z) =
  q(R z)`; that is enough to be a proof of non-existence, but I did not attempt to *find* a canonically
  regenerated auxiliary scheme, and none is proposed.

## 6. The exact missing obligation

If the campaign wants the placement quotient on the formula as shipped rather than on its physical
part, the owner's generator must produce the auxiliary (threshold/support) clauses from
isomorphism-invariant data — e.g. auxiliary variables indexed by a canonical form of the labelled
pattern they speak about, with the twin orbit canonicalised before the code is assigned. Then
`R(alpha z) = q(R z)` becomes satisfiable and the `alpha` can be written down. Until then, the
sound object is `Phi_phys`: host(58) + signed units + the physical colour/triangle clauses, with the
auxiliary machinery dropped — which is exactly the "physical only, `|literal| <= 6612`" filter the
closing test bed already uses, and this work gives an independent reason why that filter is not just
a convenience.

## 7. Files

| file | what it is |
|---|---|
| `twin_invariance.py` | clause-multiset invariance of physical / all clauses under 5 twin permutations |
| `twin_aux_obstruction.py` | profile relaxation, hashed version -> `twin_aux_obstruction.json` |
| `twin_audit_checks.py` | rigour controls (identity, exact no-hash witnesses, synthetic controls), real-case checks |
| `block555_units.py` | block reconstruction, `|T|` histogram, unit invariance for all 1,024 cases |
| `orbit_receipts.py` | per-placement orbit receipts -> `orbit_receipts.json` (1,207 receipts) |
| `extra_perm_tests.py` | B1 twins (pass physically) and specials (control, fails physically)
| `run_all.sh` | reruns everything above in order (~70 s); logs `log_*.txt` |
