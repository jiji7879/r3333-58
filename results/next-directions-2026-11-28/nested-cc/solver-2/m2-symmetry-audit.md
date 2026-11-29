# m2 — twin_symmetry.py: soundness audit and scope of the symmetry-breaking lift

Archive reviewed: `attachments/there-s-this-paper-pajj/k58-nested-solver-2.zip`,
sha256 `57e586f1...0752ed` (verified locally).  Sources read from
`.scratch/arch/k58-solver/nested-cc/` (`twin_symmetry.py` 143 lines, `root_caps.py`,
`pentagons.py`, `frozen/gluing.py`, `frozen/dense.py`, `frozen/cover_evidence.py`,
`frozen/support_tables.py`), launcher `.scratch/arch/k58.sh`.
Inputs (read-only copies from m1's directory, hashes re-checked):
`.scratch/inputs/parent-first.cnf` = `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`,
`p cnf 17847 169339`; `.scratch/inputs/capped-first.cnf` =
`244746ab5cef6633fd2258d59f277dba6d79dc6c2a41db0fdc8c3967a633f695`, `p cnf 45437 227582`
(m1's caps output; caps themselves are *not* DRAT-derived — separate link, not my direction).

Everything below was produced with the tool itself under the pinned interpreter
`repo/.scratch/k58/.venv/bin/python` (python-sat 1.9.dev22) and with my independent
reimplementation; commands and scripts are in `.scratch/` (`audit.py`, `toytest.py`,
`verify_output.py`).  Total native compute ≈ 29 s.

## 1. What the tool verifies (reproduced exactly, on the frozen parent)

`nested symmetry` = `PYTHONPATH=nested-cc:nested-cc/frozen twin_symmetry.py`
(`k58.sh` cmd_nested; the `from gluing import host` import does resolve, via that
PYTHONPATH, so the launcher is consistent with the source).

* Twin detection is a pure function of the *unit pins on edge variables*: same root
  class, no pin on the edge `(x,y)`, and equal pin vectors on edges `(x,z)` for all
  `z ∉ {x,y}`.  This is an equivalence relation (transitivity follows because
  `y~z` forces the `(y,z)` pin vector to be all-zero), and the greedy loop recovers
  full classes, so each emitted group is a clique and the generated group of swaps is
  `∏ S_{|g|}` per group.
* On the exact parent: groups `[17..29]` (13, class 1), `[35..43]` (9, class 2),
  `[49..57]` (9, class 3), each inside one root class; keys `[1..15]`;
  313 unit pins, all on edge variables (272 positive, 41 negative) — this matches the
  pins handed to me and shows that no *auxiliary*-variable unit exists in the parent.
  Doc claim "13 / 9 / 9" reproduces exactly.
* The check is per *adjacent* pair of each group (28 pairs): every edge-only clause
  whose variables touch either twin must have its image present.  Since the swap is an
  involution on literals, "images present" means the edge-only clause set is
  invariant, and invariance of the 28 generators implies invariance of all of
  `∏ S_{|g|}`.  **So adjacent swaps do suffice — for this layer.**
  My independent re-indexed reimplementation: 13339 clause-images per pair,
  28/28 pairs, **0 failures** on the parent (135308 distinct edge-only clauses) and on
  the capped file (135488 edge-only clauses).
* End-to-end tool runs (my outputs, in `.scratch/toolruns/`):
  * parent → `parent-first.sym.cnf` sha256 `836c98e808f86f216d8d337b1ae72aeb052fea2626834fe9307262c5cfad0f71`,
    3.4 s, exit 0, `clauses_added 6020`, `auxiliary_interval [17848,18239]`,
    `edge_only_clauses_checked 135308`.
  * capped → `capped-first.sym.cnf` sha256 `071c987791a58909e9607fdce2621d9d2eb180201d50531d944b2f5f182d5058`,
    3.5 s, exit 0, `clauses_added 6020`, `auxiliary_interval [45438,45829]`,
    `edge_only_clauses_checked 135488`.
  In both, the output's clause list starts with the input's clauses unchanged (parsed clause-by-clause prefix identity; the tool re-writes every line, so bytes are not identical), the 6020
  added clauses use only fresh ids in the declared interval, none reuses an input aux
  variable, and none mentions a vertex outside `keys ∪ twins`.  `28 × 215 = 6020`
  matches the documented "≈6020" exactly.
* The lex-leader layer itself is **correct as a lex constraint** (my brute force of the
  verbatim clause construction, exactly-one colour vectors, keys `[3,4]`: 256 pairs,
  136 solvable = exactly `{vx ≤lex vy}`; keys `[3,4,5]`: 4096 pairs, 2080 solvable,
  0 disagreements).  The seemingly missing implication `e_j → (col(a,x)=c → col(a,y)=c)`
  is harmless: `e_0` is true and equality is unit-forced along equal prefixes, so the
  guard `¬e_{j-1}` is false exactly at the first difference, which is where lex order
  is decided; after the first difference the `e`'s are free and no clause reads them.
  Also verified: keys are fixed pointwise by every swap (all twin members excluded).

## 2. What is *not* verified — with a counterexample, not just a disclaimer

The checker only ever inspects clauses all of whose literals are ≤ `physical`
(`= 4·C(58,2) = 6612`).  Everything else is invisible:

* parent: 34031 / 169339 clauses (20.1 %) contain a non-physical variable;
* capped file (the shape of formula used for the reported 83/145 experiment):
  **92004 / 227582 clauses (40.4 %)** contain one, and `edge_only_clauses_checked`
  covers only the other 135488;
* per adjacent pair the aux clauses touching one twin and not the other number
  1029–3220 in the capped file (121330 pair-clause incidences in total), plus 6–36
  touching both.  None of these is checked.  `twin_groups` also never sees units on
  aux variables (`abs(c[0]) <= physical` filter), so an aux-level unit could
  distinguish two "twins" without the tool noticing.

**Counterexample (explicit, reproducible: `.scratch/toytest.py`, `toy/toy.cnf`).**
A 57-clause CNF over the *same* 58-vertex layout and the *same* row id: 54 unit pins
`lit(x,x+1,0)` (which make exactly `{1,2}` the twins and leave a key list), plus one
fresh aux var `z = 6613` and clauses `[z]`, `[¬z, lit(3,1,3)]`, `[¬z, lit(3,2,0)]`.
That clause set passes *every* check the tool performs (edge layer is invariant; twins
found as `[[1,2]]`, keys `[3..17]`); the tool exits 0 and writes 215 added clauses
(receipt: `clauses_added 215`, `aux_interval [6614,6627]`,
`edge_only_clauses_checked 54`, scope "…aux-variable clauses not checked").
The input is **SAT** (explicit witness, 57 true literals), the output is **UNSAT by
unit propagation** (`z` forces `lit(3,1,3)` and `lit(3,2,0)`; the first-key lex clause
is `[¬lit(3,1,3), ¬lit(3,2,0)]`).  Hence, as a consequence of the checks the tool
performs, *output-UNSAT does not imply input-UNSAT*.
This is a gap in the tool's protocol, **not** a claim that the physical colour
permutation is unsound, and not a claim that the real row's aux layer is asymmetric.

Negative control (same script): adding one asymmetric *edge-only* clause to the same
toy makes the tool reject with `ValueError: input is not symmetric under swapping
vertices 1 and 2`.  So the edge check has teeth; the counterexample above isolates the
auxiliary layer.

## 3. What "identical pins" guarantees — layer by layer

`identical pins` guarantees the swap fixes every unit clause, and hence every quantity
the encoders derive from pins and class colours.  It does **not** make the CNF
literally invariant, because the auxiliary layers are positional:

* measured in the parent, the number of aux-clause *occurrences* of `lit(56,z,0)` vs
  `lit(57,z,0)` is 2 vs 1 for `z = 1..4` (and 389 such mismatches over all 28 pairs).
  Positional counter/atleast encodings assign different clause counts to different
  list positions, so **no permutation of the auxiliary variables can make the aux
  clause set literally invariant**; only projection-level invariance is available.
  (So the doc's "The row formula does not break this symmetry" is true only at the
  constraint level, not at the clause level.)
* Layer inventory and what would be needed:
  * gluing/triangle axioms, pins, pentagon cuts (`pentagons.py` derives cuts over
    `edge(x,y,c)` literals only): edge-only ⇒ covered by the tool's check.
  * R(3,3)=6 root caps (`root_caps.py`): for fixed `(p,d,i)` the constraint is
    `atmost 5` over the *set* `{lit(p,x,d) : x ∈ R_i, x ≠ p}`, with the bound computed
    from (twin-invariant) pins and pinned literals simplified away.  Intra-class swaps
    leave that set invariant (and `p ∈ {x,y}` caps map to each other since the family
    ranges over all `p`).  PySAT `seqcounter` encodes exactly that atmost, so any
    model extends — this is an *argument I supply from the source*, not something the
    tool checks; it is the largest unverified layer (27590 aux vars in the capped file).
  * `marked_threshold`/`support_tables` (`frozen/dense.py`): per-vertex guarded
    `atleast 14` over a candidate *set* derived from the pins, plus a *global*
    `atleast` over the selector variables; the same set-level argument applies because
    twins have identical candidate sets and the selector set is invariant as a set.
    Again: not checked by the tool, and not literally clause-invariant (see above).
  * colour-pivot clauses: only present if that layer is applied; the docstring's "the
    colour-pivot clauses touch no twin vertex" is an unverified narrative claim (the
    parent contains no pivot clauses; I did not obtain the pentagon+caps+pivot file).

## 4. Scoped lifting statement

* Correct and verified: `OUT.cnf` = `IN.cnf` + lex-leader clauses; `OUT` UNSAT ⇒
  `IN ∧ lex` UNSAT ⇒ every model of `IN` violates the lex clauses.
* To conclude `IN` UNSAT one additionally needs: for every model of `IN` there is a
  product of twin swaps (per group) whose image satisfies the lex clauses **and is a
  model of `IN`**.  The edge layer of that statement is verified by the tool; the
  auxiliary layers are only covered by the projection argument of §3, which the tool
  does not check and which my counterexample shows cannot be taken for granted.
  A sufficient (and checkable) alternative: re-encode the row under the twin
  permutation with the same deterministic encoder and require the two clause sets to
  agree under the induced full variable map; or extend the checker to a clause-level
  aux-block map.
* Nothing here upgrades to the row level: the searched input already contains the caps
  (not DRAT-derived) and pentagon cuts, so `OUT` UNSAT ⇒ `capped+pentagon` UNSAT ⇒
  (needs the caps link) `parent` UNSAT ⇒ (needs the whole cover, 17847-row recipe and
  the K58 argument) a Ramsey bound.  The reported 83→145 closes, 197→66 untried,
  depth 86→36 are closure statistics of the *symmetry-broken output*, i.e. search
  behaviour on "input + symmetry breaking", and are not completion or proof
  statistics for the row; they also are single-run numbers on one row.
