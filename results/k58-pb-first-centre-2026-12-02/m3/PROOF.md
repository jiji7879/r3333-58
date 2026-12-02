# Exact first-centre palette quotient: 144 cases to 24

## Result and scope

For the supplied `pb58c.py` / `pb58w.py` encoding, the following 24 cases are an exhaustive replacement for the 144 generated cases, with explicit model transfer in both directions. Use `palette = 0` (the identity permutation `(0,1,2)`) and retain:

| centre kind `k` | root positions `i0` |
|---|---|
| U | `0, 1, 2` |
| T | `0, 1, 2, 4, 5, 6, 7, 9, 12` |

Make that choice independently for the centre kind `k`, for **each** fixed root kind `U` and `T`. Thus there are $2(3+9)=24$ targets. Every target represents exactly six original palette cases. The precise keys and valid `pb58c_case` arguments are in `reduced_cases.json`.

This uses no UNSAT/UNKNOWN information and does not delete a case because it looks difficult. It leaves the frozen degree caps, support constraints, root kind, centre kind, root-position representatives, and witness set unchanged. No solver was run. Exactness here means a model-equivalent replacement for the supplied 144-formula family; it is not an independent proof of that family's original coverage of all balanced K58 colourings.

## 1. Finite automorphism calculation

Write $m^k_{ij}\in\{0,1,2\}$ for the attached 15-vertex template of kind $k$. A palette-augmented automorphism is a pair $(e,p)$, where $e$ is a vertex permutation, $p$ is a permutation of the three local colours, and

$$m^k_{e(i),e(j)}=p(m^k_{ij})\qquad(i\ne j).$$

`symmetry_audit.py` enumerates these maps by exhaustive partial-map backtracking for each of the six fixed $p$, then rechecks every returned map directly on all $15\cdot14$ ordered off-diagonal entries. It finds:

| kind | colour-preserving maps ($p=\mathrm{id}$) | all palette-augmented maps | induced local palettes |
|---|---:|---:|---:|
| U | 10 | 60 | all 6 |
| T | 2 | 12 | all 6 |

These agree with, but do not depend on, the repository's `K58.named15_exact` and `K58.palette_15`. A separate exhaustive cross-template search finds **zero** palette-augmented U-to-T isomorphisms, so this group cannot merge the two kinds or the two fixed root kinds. The actual search uses the `DIFFERENCE_COLORS` and `TRADE` values parsed from the supplied `pb58w.py`, whose source hashes are recorded in `symmetry_summary.json`.

The colour-preserving position orbits independently computed by the same exhaustive data are

* U: `[0,3,5,7,14]`, `[1,6,9,10,11]`, `[2,4,8,12,13]`;
* T: `[0,3]`, `[1,11]`, `[2,8]`, `[4,13]`, `[5]`, `[6]`, `[7,14]`, `[9,10]`, `[12]`.

In particular, their least elements are exactly the root representatives already used by `pb58c.py`.

## 2. Why six palettes collapse without recolouring the host

Let $q$ be the centre palette. Ignoring the common final `+1` used for physical colour numbers, its pinned template is $q(m_{ij})$ and host 0 occupies template position $i_0$. If $(e,p)$ is palette-augmented, then

$$q(m_{ij})=(q\circ p^{-1})(p(m_{ij}))
             =(q\circ p^{-1})(m_{e(i),e(j)}).$$

Thus the source case $(q,i_0)$ and target case $(q\circ p^{-1},e(i_0))$ are the same **named-colour** template after a vertex relabelling. The action is

$$(q,i_0)\longmapsto(q\,p^{-1},e(i_0)).$$

Taking $p=q$ changes the target palette to the identity. Its root position $e(i_0)$ need not itself be one of the retained representatives, but a colour-preserving automorphism then moves it to its existing representative. Composing the two vertex maps gives one map $E$ satisfying

$$m_{E(i),E(j)}=q(m_{ij}),\qquad E(i_0)=r,$$

for a retained root representative $r$. This is not the invalid colour-only parent-1500 argument: **no global colour permutation is applied**, and the fixed root template is not altered.

Enumerating the action on all $6\cdot15=90$ palette/position pairs gives three U components of size 30 and nine T components of sizes $12,12,12,12,6,6,12,12,6$. On the original root-representative slice, every component has exactly six supplied cases, one for each palette.

## 3. Explicit transfer of the canonical layouts and all case pins

For a source case, let $P_i$ be `place[i]`; for its palette-0 target let $P'_i$ be the corresponding canonical placement. Using $E$ above, define

$$\rho(P_i)=P'_{E(i)},\qquad \rho(v)=v\quad(0\le v\le15).$$

For each non-root outer cell, extend $\rho$ arbitrarily (the receipt uses sorted order) from unused source vertices to unused target vertices. This is well-defined because the root-star colours agree:

$$q(m_{i_0,j})=m_{E(i_0),E(j)}=m_{r,E(j)}.$$

The source and target template vertices therefore occupy the same outer cell, with equal used and unused counts in that cell.

For every one of the 144 original cases, `case_transfers.json` records a concrete $E$ and a full 58-vertex permutation $\rho$. The checker verifies that each $\rho$:

1. is a bijection, fixes vertices `0..15` pointwise, and preserves each of the three 14-vertex outer cells setwise;
2. maps all **42 variable red-link sign literals** (14 positive, 28 negative) exactly to the target signs;
3. maps all **91 variable internal-link colour units** exactly to the target colours.

That is 133 checked variable case literals per source case. The 57 root-cell units are common base pins and are preserved within each outer cell; the 105 root-template units are fixed pointwise. A deliberate recolouring of one target internal pin is checked to break the equality, as a nontriviality control. Every target occurs for exactly six source cases.

## 4. Why the complete base and witnesses transfer

Because $\rho$ fixes the root and every red-neighbour vertex `1..15`, and permutes vertices only inside their original outer cells:

* exact-one-edge and monochromatic-triangle clauses are invariant;
* all root-cell and fixed root-template pins are fixed;
* every `hi=15` red / `hi=14` non-red degree constraint is preserved;
* every outer-cell `lo/hi` support constraint is preserved, including the own-cell `lo=3,hi=5` and cross-cell `hi=5` rules.

Sequential-counter auxiliaries can simply be recomputed from the transported physical edge assignment; they are not required to keep their old values.

The six witnesses are at centres `2..7`, all fixed pointwise. Their common candidate set is
$\{0\}\cup B\cup C\cup D$, also preserved. For each witness independently, retain its existential template-kind and palette selector and its template-colour variables. Transport only its placement variables by

$$y^{\mathrm{target}}_{\rho(v),i}=y^{\mathrm{source}}_{v,i}.$$

The red-support equivalence, both injectivity directions, and all template-edge implications then hold at the target. This preserves the original semantics: exactly 15 red candidates, a bijection from template positions to that support, and exactly the selected U/T palette colours on its internal edges.

The inverse permutation and inverse placement map give the reverse direction. Hence this is a bijection on physical satisfying models, with existential auxiliaries re-extendable in both directions—not merely a one-way strengthening or an equisatisfiability guess. For a fixed `nwit`, every target uses the unchanged `pb58c.build`; no replacement CNF is introduced.

## 5. No additional direct global-colour quotient with the attached witness set

The red colour cannot move under a direct root-star/pinned-support symmetry, so only the three non-red colours remain as candidates. A global non-red colour permutation also has to preserve the named root pins. With an outer-cell permutation, this requires a palette-augmented automorphism $h$ of the fixed root A template. For a direct case-to-case symmetry of the attached six-witness formula, it must also fix centre 1 (A-local position 0) and preserve the numbered witness set `2..7` (A-local positions `1..6`).

Exhaustively restricting the already enumerated root-template maps by these two conditions leaves only $(h,p)=(\mathrm{id},\mathrm{id})$, for root kind U and for root kind T. Consequently global colours add no further merging to the 24 direct case orbits. Permuting unused vertices inside a cell is already part of the transfers above and does not identify any of the 24 representatives.

This condition matters. As a deliberately labelled **counterfactual**, if all 15 centres carried witnesses and one only stabilized centre 1, root U would additionally permit the local colour swap `(0,2,1)`. The corresponding computed orbit counts would drop from 3 to 1 for root-U/centre-U and from 9 to 2 for root-U/centre-T. Those extra reductions are **not valid for the attached centres-2..7 formula**: the required root maps move its numbered witness set. Centres without an attached witness cannot silently be given one; in particular, the base does not give every such centre a 15-vertex red link classified by the witness gadget.

The delimiting statement is therefore precise: 24 are the exact orbits under the named-colour layout transfers and the global root/centre/witness-preserving colour symmetries audited here. This does not rule out an unrelated second-level mathematical case split.

## 6. Reproduction and evidentiary limits

From this directory:

```bash
python3 symmetry_audit.py > symmetry_summary.json
python3 -m py_compile symmetry_audit.py
```

The command regenerates `case_transfers.json` and `reduced_cases.json`, checks all assertions, and records their SHA-256 hashes in the summary. The final measured audit run was 0.11 s elapsed, 0.10 s user CPU, with maximum RSS about 20.8 MB. It used no SAT solver and generated no DRAT data.

Artifacts:

* `symmetry_audit.py`: independent finite enumeration, full transfer construction, controls, and manifest generator;
* `symmetry_summary.json`: orbit sizes, stabilizer restrictions, source/artifact hashes;
* `case_transfers.json`: all 144 explicit extended-template and physical-vertex maps;
* `reduced_cases.json`: the exact 24-case manifest.

No per-case runtime improvement has been measured, and no pilot is requested merely to justify this mathematical quotient. The reduction in instance count is exactly $144/24=6$, not a measured sixfold solver speedup. There is no new SAT, UNSAT, UNKNOWN, proof-replay, or closure evidence here. The $(15,14,14,14)$ wall and the actual multicolour Ramsey status remain untouched by this symmetry result.
