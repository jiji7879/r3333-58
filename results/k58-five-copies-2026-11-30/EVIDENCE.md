# Computational evidence for direction d3 (member m2, swarm smx3j4zyc)

All scripts are in `work/`; all models were re-checked by an independent verifier
(`verify()` in `work/pattern.py` / `work/pattern2.py`, plus `work/census.py` and
`work/stats.py`, plus a third one-off edge-and-triangle replay) that recomputes
every triangle of the colouring and every pin. No solver output is accepted as a
certificate for a *negative* claim anywhere in this note; every negative-sounding
statement below is a timeout and is labelled as such.

## 1. The `(3,3,3)`-free colourings of `K_16`: 72 colourings, 2 classes

In any `(3,3,3)`-free colouring of `K_16` every vertex has exactly 5 neighbours of
each colour (each colour-`c` neighbourhood is 2-coloured without mono triangle, so
`<= 5` by `R(3,3)=6`, and the three degrees sum to 15). So every colour class is a
triangle-free 5-regular graph on 16 vertices, and one class is one of the 388
unlabelled such graphs:

    geng -q -t -d5 -D5 16 > tf5_16.g6          # 388 graphs, 2.9 s
    python3 classes16.py                        # all splits, then exact quotient

`classes16.py` decides, for each of the 388 candidates `G1`, whether
`K_16 - E(G1)` splits into two triangle-free 5-regular graphs; it enumerates **all**
splits with blocking clauses and quotients the resulting colourings exactly by
`S_16 x S_3` (isomorphism test on the edge-coloured complete graph, all 6 colour
relabellings).

Result, reproducing `results/k58-catalogue-completeness-2026-11-30/summary.json`
(K16: `candidate_graphs 388, colourings 72, isomorphism_classes 2`):

* exactly **one** candidate graph (index 387 in geng order) admits a split;
* it admits **72** splits — i.e. 72 colourings, **not one**;
* these fall into exactly **2** classes under `S_16 x S_3` (size 60 and 12 splits,
  i.e. 360 and 72 of the 432 colour-relabelled solutions);
* in every one of them each colour class has 40 edges, 0 triangles, `mu = 2` for
  every non-adjacent pair (so `srg(16,5,0,2)`, the Clebsch graph) and
  independence number 5 (`check16.py`).

**Correction.** An earlier draft of this note claimed the `K_16` colouring is unique
up to relabelling and colour permutation. That is false; the catalogue has two
`S_16 x S_3` classes. The cause was a defective method: `decompose16.py` called the
solver **once per candidate graph** and appended the first model, so it could only
ever report one split per graph and could not see a second template.
`decompose16.py` is superseded by `classes16.py`; the numbers above are the
corrected ones. Note that MATH.md L4 (the independence `<= 5` bound) never used
uniqueness, and the Clebsch / independence-5 properties hold in both classes.

## 2. The five-copies pattern is consistent up to `n = 41`

Encoding (`work/pattern.py`, `work/pattern2.py`, `work/pattern3.py`): variables
`x[e][c]` for each edge and colour in `{0,1,2,3}`; exactly-one colour per edge;
for each triangle and colour the clause `not(x[e1,c] and x[e2,c] and x[e3,c])`; the
pins `kappa(q,z) = 1` for `q in Q = {16..20}`, `z in Z = {0..15}` and
`kappa(q,x) != 1` for every other `x` (so that `N_1(q) = Z` **exactly**).
`pattern3.py` additionally posts the redundant clauses `d_c(v) <= 16` (MATH.md L1),
which are logical consequences and therefore cannot change satisfiability; this was
needed to get `n = 41` through.

| n | result | time | file |
|---|---|---|---|
| 21, 24, 27, 30, 33 | SAT (verified) | < 1 s each | `model_21..33.json` |
| 36 | SAT (verified) | 0.8 s | `model_36.json` |
| 39 | SAT (verified) | 68 s / 26 s | `model_39.json`, `model_39p.json` |
| 40 | SAT (verified) | 3.6 s | `model_40p.json` |
| **41** | **SAT (verified)** | 502 s | `model_41d.json` |
| 42 | no answer within 100–850 s | — | — |
| 43 | no answer within 850 s | — | — |
| 45, 48 | no answer within 100–120 s | — | — |

Independent (non-SAT) cross-check: a min-conflicts / simulated-annealing search
(`work/localsearch.py`, `work/ls2.py`) on `n = 42` with the same pins reached a
best of 17 and 29 monochromatic triangles respectively, i.e. it did **not** find a
model and did **not** prove one absent. Inconclusive, no claim made.

**Pinning caveat.** The `--pinZ` runs pin the inner colouring of `Z` to one of the
two catalogue templates. That is a restriction of the search, not of the pattern:
the resulting models are valid good colourings (verified edge by edge), but a
`pinZ` run that returns UNSAT would only rule out that template. Any future
exhaustive search must run both templates or prove the orbit reduction.

Census (`work/census.py`) of the verified models — largest group of vertices sharing
one identical colour-`c` neighbourhood, with its size:

| model | colour 0 | colour 1 | colour 2 | colour 3 |
|---|---|---|---|---|
| `n=30` | 1 (size 13) | **5 (size 16)** | 1 (5) | 1 (5) |
| `n=39p` | 1 (8) | **5 (16)** | 1 (8) | 1 (7) |
| `n=40p` | 1 (9) | **6 (16)** | 1 (9) | 1 (8) |
| `n=41d` | 1 (7) | **5 (16)** | 1 (9) | 1 (9) |

`model_40p` has a sixth vertex (27) with the same colour-1 neighbourhood as the
five pinned twins; `model_41d` has exactly the five (16–20). Their degree vectors
`(d_0,d_1,d_2,d_3)` in `model_41d` are `(8,16,7,9)`, `(7,16,9,8)`, `(8,16,9,7)`,
`(8,16,8,8)`, `(7,16,7,10)`: colour-1 degree exactly 16, the other three summing to
`4 + |W| = 24`, each `<= 16`, exactly as MATH.md L7(1) requires. All `|W| = 20`
vertices have at least one colour-1 neighbour in `Z` (143 colour-1 edges `W`–`Z`),
as L4/L6 predicts.

## 3. The counting in the note's question 1 has slack (arithmetic + one finite census)

With `n = 58`, `r = 5`, `|Z| = 16`, `|W| = 37`:

* per twin `q`: `sum_{c=0,2,3} d_c(q) = 4 + 37 = 41` with each `d_c(q) <= 16`, so
  `9 <= d_c(q) <= 16`; total slack `3*16 - 41 = 7`;
* splitting off the edges inside `Q`: `sum_q |N_c(q) ∩ W| <= 80 - 2 e_c(Q)` and
  `sum_c e_c(Q) = 10`, so `sum_{c,q} |N_c(q)∩W| = 5*37 = 185 <= 240 - 20 = 220`:
  slack 35;
* colour-1 edges between `Z` and `W`: at least 37 (MATH.md L4) and at most
  `16 * 11 = 176` (each `z` already has 5 colour-1 neighbours in `Q`): slack 139;
* `W`-vertex to `Q`: 5 edges in three colours, each colour class independent in the
  relevant colour graph on `Q`, so `a_c <= alpha_c(Q)`. **Correction:** the earlier
  draft wrote "a triangle-free graph on 5 vertices has independence number >= 3".
  That is false — `C_5` is triangle-free with `alpha(C_5) = 2` — so the worst-case
  per-colour bound is 2, not 3. The rule is nevertheless slack, by an exhaustive
  census (`work/k5alpha.py`, all `3^10` colourings of `E(K_5)`, keeping the
  triangle-free ones): the attainable tuples `(alpha_0,alpha_1,alpha_2)` are the 16
  listed in `work/k5alpha.json`, each has `sum alpha >= 8` (minimum at `(2,3,3)`
  and its relabellings), while `a_0 + a_2 + a_3 = 5`. So `sum_c alpha_c(Q) >= 8 > 5`
  and no `w in W` is forced to violate the rule.

None of these inequalities is tight, which is consistent with §2.

## 4. What is *not* claimed

* No UNSAT claim: `n = 42, 43, 45, 48` are timeouts, not evidence.
* No statement about `K_58`, the cover, the row `00457a253b04`, or the frozen
  artifacts; nothing here touches `five_copies.cnf`, `capped.cnf` or the
  `65,787 / 28,741 / 8,064` accounting.
* The models establish (i) realisability of the five-copies pattern on `<= 41`
  vertices and (ii) that L1–L7 alone do not exclude the pattern. They do **not**
  establish that every argument from the colouring axioms plus counting on
  `Q ∪ Z ∪ W` at `n = 58` must fail: an inequality may well use `|W| = 37` or
  `n = 58` explicitly while only ever discussing those vertex sets. What follows
  from §2 is narrower: a refutation cannot be a *size-independent local*
  contradiction confined to at most 41 vertices; it must exploit additional
  vertices, `n`-specific counting, or row-specific structure.

## 5. Relation to the upstream question 3 (scope statement only)

The verified models contain five vertices with one and the same colour-1
neighbourhood, so the colouring axioms alone do not forbid "another sender with
exactly the same colour-1 neighbourhood"; they do not even forbid four more. Hence
any such exclusion must come from the frozen cover/root/marked-vertex selection
semantics, from row-specific clauses, or from an argument that genuinely uses more
than 41 vertices. I have not read the cover artifacts, so this is a statement about
what my lemmas can support, not about the cover.
