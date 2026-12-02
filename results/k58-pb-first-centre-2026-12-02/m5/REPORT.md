# m5: exact support/cross-word audit and compact normal-form witness bank

## Outcome and scope

There are two independently executable results here:

1. A fixed-`(kind, palette, root-position)` red-link witness uses **196 auxiliary
   variables and 19,362 clauses**, rather than the attached witness's **972
   auxiliary variables and 589,295 clauses**. This is a branch-local encoding,
   not permission to fix an arbitrary root in the original unbranched formula.
2. An explicit local label normalization reduces the exact satisfiability cover
   for each witness to **12** keys: palette 0 and U root representatives
   `{0,1,2}` or T root representatives `{0,1,2,4,5,6,7,9,12}`. It preserves
   every host, red support and physical edge colour and has an inverse
   reconstruction for the old auxiliary placement. It is not the invalid
   parent-1500 global palette quotient.

3. Guarding those 12 banks with one selector each gives an **unbranched** exact
   replacement with 2,364 auxiliary variables and 232,411 clauses per witness.
   m6 independently accepted both model-transfer directions and built a full
   six-witness target with 1,840,112 clauses instead of 3,981,416. The local
   component and DIMACS identities replay in `candidate12.py`.

m5 launched no K58 solver and no case is claimed UNSAT. The
`(15,14,14,14)` wall and actual `R(3,3,3,3)` status are unchanged here.
Clause counts and artifact identities are measured; solver benefit is not yet
measured. A fresh pilot and any proof replay remain separate obligations.

## Inputs read and actual files located

The three supplied scripts were read first:

- `attachments/see-what-you-can-qcx4/pb58c.py`
- `attachments/see-what-you-can-qcx4/pb58w.py`
- `attachments/see-what-you-can-qcx4/pb58w_run.py`

Repository inspection included `tools/pb/{balance,encode,pbdata,cegar}.py`, the
PB notes/self-tests, the frozen support selector engine, and the actual endgame
supplement in `results/k58-pb-endgame-tables-2026-12-02/`. The PB codegree-14
encoder is a different problem formulation and was not used to alter this
case's red15/nonred14 caps.

The actual table paths and hashes are:

```text
support_masks.json  29efe1fe47d1866e89d9371de75d68792cc0533ff60c49aaaa75f24bce583a90
cross_words.json.gz b6b6790836c37a374edf8f2b57cae9cf21214ba86ca1069287d058bc5d3ef0be
```

`audit_artifacts.py` independently rebuilt the support masks, all 62 rooted
charts and all 115,200 distinct cross words, comparing complete semantic sets,
not just list lengths. It passed in 7.05 seconds with about 199 MiB maximum
RSS. The full receipt is `artifact-audit-receipt.json`.

### Delimiting facts about the supplied tables

- `support_masks.json` has 96/112/71/83 entries for U16/T16/U15/T15. For the
  K15 files, the size breakdown is U15 `60 P4 + 11 C5` and T15
  `72 P4 + 11 C5`.
- The masks use one fixed raw marked colour and path colour. **Every root's
  raw-colour-0 class occurs in the catalogue, but none of its raw-colour-1 or
  raw-colour-2 classes does.** This was checked for all 62 rooted charts and
  independently explained by the mask predicate. Reusing the unchanged mask
  list for each of the three attached outer cells is therefore incomplete;
  an explicit coordinate/colour transport is necessary.
- `cross_words.json.gz` contains colours between three *ordered template
  supports*, not assignments of actual host vertices. The raw words aggregate
  roots, palette/group permutations and order choices. The file loses that
  provenance, so a host mapping and a single-template realization cannot be
  inferred merely by choosing an arbitrary mask and an arbitrary word.
- Once kind, palette, root position and all template-to-host labels are fixed,
  every cross word is already determined by the U/T matrix. Adding its 65 or
 75 physical colour entries is then redundant. Conversely, the table alone is
  not a replacement for the full incidence/injectivity constraints.
- The repository's `support_tables.support_clauses` is a guarded selector
  implication for already classified target arms; the attached 14-vertex
  outer cells are not supplied to it as classified target templates. The
  cross-word file has no production consumer in the current repository.
  Treating either file as a drop-in replacement for `F.witness` would be
  unsupported.

This is why the compact bank below uses exact matrix incidence rather than
pretending that the supplied masks are host-support catalogues.

## Attached baseline

For each witness, `outside` has 43 candidates. Direct generation and independent
arithmetic agree on:

| family | count |
| --- | ---: |
| kind/palette selector choice | 67 |
| selector to template colours | 1,260 |
| template-colour pairwise exclusion | 315 |
| mapped-to-red | 645 |
| red-to-mapped | 43 |
| host at most one template position | 4,515 |
| position covered | 15 |
| position at most one host | 13,545 |
| gluing, `105*43*42*3` | 568,890 |
| **total** | **589,295** |

Auxiliary variables are `12 + 105*3 + 43*15 = 972`. Gluing is 96.57% of the
clauses. The semantic projection is an injective placement `p` of all 15
template positions into precisely the 15 red candidates, with

```text
E(p_i,p_j) = 1 + palette[T_kind[i,j]].
```

Both red-to-mapped and mapped-to-red directions are retained below.

## Local normalization: 180 auxiliary keys to a 12-key exact cover

Fix an old kind `k`, palette permutation `pi`, and placement `P`. For every
`k,pi`, `normal_forms.palette_realizer` finds a vertex bijection `q` such that

```text
T_k[q_i,q_j] = pi[T_k[i,j]]     for every i<j.
```

All 12 identities were found independently and all were also cross-checked
against m6's independently generated realizers. Define `P'[q_i] = P[i]`.
Physical edges and their colours do not change, but the same chart is now a
palette-0 placement of `T_k`.

Host 0 starts at `old_root = P^{-1}(0)` and moves to `q[old_root]`. Enumerate
the colour-preserving automorphisms `g` of `T_k` (10 for U, 2 for T). Choose
one with `g[q[old_root]] = r`, where `r` is the minimum representative of that
root orbit, and relabel again by `g`. This yields the normal key `(k,0,r)`.
There are `3+9=12` keys. The combined source-to-normal bijection `h` satisfies

```text
T_k[h_i,h_j] = pi[T_k[i,j]],    normal[h_i] = P[i].
```

The inverse old placement is exactly `P[i] = normal[h_i]`. Thus no physical
colouring is added or removed by the normal-form cover. This argument applies
locally and independently to a witness at centre 2 (and likewise to any other
witness); it does not permute centre 1's case pins or global host colours.

`normal_form_controls.py` transferred all 180 old parameter keys to all 12
normal keys, reconstructed every old placement, preserved its physical support,
and evaluated the compact clauses after every transfer. It passed in 2.15
seconds. This is a satisfiability/refutation cover statement; no all-case
sweep is proposed.

With pair-overlap cardinalities added separately, the normal keys have four
representatives of each margin shape `(4,5,5)`, `(5,4,5)`, `(5,5,4)`. For any
fixed parent shape, direct finite products give:

| centre-2 cover | raw | outer-13-only exclusion | current codegree-12 bound |
| --- | ---: | ---: | ---: |
| old 180 template parameters | 28,800 per parent | 28,500 per parent | 27,720 per parent |
| 12 normal parameters | **1,920 per parent** | **1,900 per parent** | **1,848 per parent** |
| physical supports only | 480 per parent | 475 per parent | 462 per parent |

The raw arithmetic is `4*180 + 8*150 = 1920`; the historical outer-13-only
arithmetic is `4*177 + 8*149 = 1900`. Subsequently m4 independently derived
and kernel-checked `nonred_edge_red_codegree_le_twelve` in
`m4/BalancedGlobal.lean`, using only the expected foundational axioms. Centres
1 and 2 are pinned by a non-red root-template edge, and host 0 is a common red
neighbour, so `1 + sum(q) <= 12`, hence `sum(q) <= 11`. This supersedes the
outer-13-only filter: same-shape support margins retain 170 q-vectors and mixed
margins retain 146, giving `4*170 + 8*146 = 1848`.

The normalized factor is exactly 15 in every column. The current normalized
count over 144 parents would be 266,112 branch instances, but this is a finite
satisfiability cover count, **not an authorization or recommendation for a
scale-out**. In particular `q=(4,4,4)` has outer sum 12 and is an impossible
negative control, not a live pilot branch. The 1848 template-labelled branches
also are not smaller than the 462 physical-support-only possibilities; they
are different encoding choices and must not be conflated.

There are two distinct notions of disjointness. The map from old auxiliary
valuations is many-to-one (180 old parameter keys collapse to 12), but the 12
normalized **physical feasible sets are disjoint**. For two normalized
embeddings of the same physical link, different kinds would give a
palette-augmented U/T isomorphism, which m3's accepted exhaustive computation
rules out. With the same kind `k`, if the placements are `P` and `Q`, the label
permutation `g = Q^{-1} P` belongs to `Aut(T_k)`, because
`E(P_i,P_j) = E(Q_g(i),Q_g(j))`. If host 0 is at roots `r,s`, then `g(r)=s`, so
both roots have the same orbit representative. Thus kind and representative
are intrinsic physical invariants; q is likewise intrinsic. The 1,920 raw or
1,848 codegree-12 key/q branches are therefore physically disjoint, without
claiming a disjoint bijection of the old 180-key auxiliary assignments.

## Exact compact encoding of one normal/fixed branch

Let `X_1,X_2,X_3` be the three disjoint 14-vertex outer cells. Fix `(k,pi,r)`.
The base already pins host 0 into cell 0, `E(a,0)=red`, and the colour of every
edge `(0,v)` by the cell of `v`.

For every `i != r`, create mapping variables only for

```text
v in X_{pi[T_k[r,i]]+1}:    y[v,i].
```

There are exactly 14 positions times 14 hosts = 196 variables. Host 0 is fixed
at position `r` without an auxiliary variable.

Clauses are:

1. `y[v,i] -> E(a,v)=red`, and conversely every red outside host implies its
   list of at most five possible mapping variables.
2. Each host has at most one position and each position has at most one host.
   Every non-root position has at least one host.
3. For every non-root template pair `i<j` and compatible host pair, assert
   `y[v,i] & y[w,j] -> E(v,w)=1+pi[T_k[i,j]]`.

Root-star gluing clauses are not needed: the candidate lists plus the existing
cell pins are exactly those implications. No generic marginal cardinality is
re-added or counted as an optimization.

There are 26 template pairs inside a root colour class and 65 between classes.
A same-cell ordered compatible pair count is `14*13`, and a cross-cell count is
`14*14`. Hence the gluing bank has

```text
26*14*13 + 65*14*14 = 4,732 + 12,740 = 17,472 clauses.
```

The complete measured count is:

| family | clauses |
| --- | ---: |
| mapped-to-red | 196 |
| red-to-mapped | 42 |
| host at most one | 364 |
| position coverage | 14 |
| position at most one | 1274 |
| non-root gluing | 17,472 |
| **total** | **19,362** |

Widths are `{2:1834, 3:17472, 5:14, 6:28, 14:14}`. The single-witness saving
is 569,933 clauses, a 30.43-fold reduction, and 776 fewer auxiliary variables.
Replacing only centre 2 in a six-witness attached case, before any additional
overlap counters, changes `3,981,416` to `3,411,483` clauses. This arithmetic
is not a claimed measured runtime improvement.

### Equivalence and reconstruction

**Old to compact.** Given an old placement with the chosen `(k,pi,r)` and host
0 at `r`, set exactly its 14 non-root `y` variables true. Its red support is the
placement image, so both red equivalences hold. Injectivity gives both at-most
families; full placement gives coverage. Root-star colours agree by old
embedding semantics and the cell pins, hence every host used for position `i`
is in the compact candidate list. The remaining old gluing identities are
precisely the compact ternaries. For an arbitrary old placement, first apply
the normalization above, which changes only template labels.

**Compact to old.** Coverage and the two at-most families give 14 distinct
outside hosts plus host 0, hence an injective full placement. Both red
implications make its image exactly the red candidates. Candidate lists give
all 14 root-star colours, and gluing gives the other 91 colours. Therefore the
original selector, template-colour and full 645-variable `y` valuation can be
reconstructed directly; `decode` returns the physical placement, and the
normal-form inverse reconstructs the old source-labelled placement when used.

Thus this is projection-equivalence with explicit witness reconstruction, not
a relaxed support-count constraint or a merely satisfiability-preserving gadget
with an unspecified reverse map.

## Unbranched six-witness candidate

`candidate12.py` packages the unbranched construction. For one centre, allocate
12 selectors `(k,r)`, constrained exactly-one, and instantiate the fixed bank
at palette 0 for each of the 12 normal keys. Guard **every** clause in bank
`(k,r)` by that bank's negated selector. Each bank therefore contributes
19,362 gated clauses; the selector layer contributes 1 long and 66 binary
clauses:

```text
auxiliaries = 12 + 12*196 = 2,364
clauses     = 67 + 12*19,362 = 232,411 per witness.
```

For old-to-new reconstruction, normalize the old placement, activate only its
normal bank, set that bank's y variables, and set every other bank y false.
All clauses in inactive banks contain their false selector's negation and are
satisfied. For new-to-old reconstruction, exactly one bank is active; its
coverage, red equivalence, injectivity and gluing give a palette-0 placement,
from which the attached selector/template-colour/full-y valuation follows
immediately. Physical edge variables and the base pins are untouched.

m6 independently replayed both directions with explicit valuations for all
180 old source keys and every selected new bank, and reported the witness-only
DIMACS SHA256
`a0acd6d5ed85b18340662a3f5ed052f68e736b38214d6cfcfa5ebbef2b86acfb`.
`candidate12.py` reproduces that identity in about 0.2 seconds without solving;
the fixed component it reads has SHA256
`313a058e2fcbae33a922e0111cd6a099d8baf69de996931ec6c5a262a5a99882`.

The no-witness attached base has 158,445 variables and 445,646 clauses. m6
built all six witness blocks at centres 2..7 and retained that base prefix.
The resulting artifact has 172,629 variables and
`445,646 + 6*232,411 = 1,840,112` clauses, versus the attached 3,981,416:
**53.782473% fewer clauses**, with 8,352 additional witness auxiliaries.
That full build receipt records SHA256
`4d3e2864e67a10e1b7649230c4edd4b4ede1c089dfbf24d9a927ec7fa8678a9e`
for parent U/U0/root0. It was built and not solved; the parent identity alone
must not be recycled as a claimed fresh pilot.

m7 independently reconstructed that same clause generator and first reproduced
the root-0 hash. Its genuinely fresh U/U0/root1 fallback target (retained in
m3's 24-parent list and not among the old eight samples) has the same variable
and clause counts and SHA256
`d15e131862ef015d13bab6b5add9115cc0fc999ebae7db212b03d94398a649c5`.
m5 directly hashed the 50,903,277-byte file and checked its DIMACS header.
m5 approved a run only after independent generation and the coordinator's
single-job check. m7 has since held this fallback while m2's smaller
shared-role candidate is checked; no m5 pilot or runtime result exists.

Runtime, conflict and proof-size benefits remain unmeasured until a genuinely
fresh representative pilot is admitted and run by m7.

## Reproduction

From `.ultramath/smx5txy4h/m5/`:

```bash
python3 controls.py
python3 normal_form_controls.py
python3 candidate12.py
python3 audit_artifacts.py TABLE_DIR artifact-audit-receipt.json
```

- `controls.py`: all 180 explicit fixed-branch embeddings pass every generated
  clause, with placement decoding; mutated colour/duplicate-host/missing-red
  valuations fail as expected. These mutations are valuation controls, not
  UNSAT claims. Runtime about 1.4 seconds.
- `normal_form_controls.py`: 180-to-12 transfer and inverse checks, overlap
  arithmetic, compact-clause replay; about 2.2 seconds.
- `controls-receipt.json`, `normal-form-receipt.json`, and
  `artifact-audit-receipt.json` contain machine-readable receipts.

## What remains before any pilot

The fixed bank, 12-key cover and unbranched all-six candidate have independent
semantic acceptance from m6; m7 also audited the fixed-bank projection and
normalization. If the second-level route is used, m8 must bind the normal key
and a live overlap vector (`sum(q)<=11`) into the intended CNF. For the simpler
unbranched route, m7 should choose a genuinely fresh representative parent,
record that exact complete CNF's SHA256 before solving, and use no unreported
m4 add-ons if encoding runtime is the measured variable. A production UNSAT,
if any, requires complete raw DRAT and independent `s VERIFIED` replay. No SAT,
UNSAT, UNKNOWN, timing, conflict-throughput or wall-closure claim is made here.
