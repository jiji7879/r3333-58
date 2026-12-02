# UPDATE 7 / parent 1500: independent coverage and encoding audit

**Outcome: structural identities and the tail-orbit coverage argument check out. No near/far case, $F_{18}$, parent 1500, frozen-cover row, or Ramsey bound is closed by this work.** The two requested solver targets are now independently reconstructed, byte-compared with the Update-7 exporter, and hashed below. The 154 JSON records are timing records, not certificates and not a complete residual ledger by themselves.

## 1. Inputs and independent programs

Frozen row:

```text
research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf
p cnf 17847 169339
SHA256 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
```

Other source identities:

| object | SHA-256 |
|---|---|
| `1500_x18.open.json` | `b11e0ebfd9a402aa7e37e735a7e41ab20310d27f00fa96cbabe3d9c5e0bb9e31` |
| Update-2 `sender_cases.py` | `717f6774ecd317cf66b7068e94da83da28a541f2b518c5da947bfae370da7029` |
| `k58m7.py` | `c01e4a81bea72a5fce3c7f14096ae6f133d3efafc683e3f0a96be8004cf8ad26` |
| Update-7 `near_split.py` | `cc1e73524c824d46eb079c9ddd42f0534e8e97bb4307f6fd8eb58ee23571c784` |
| Update-7 `near_copy.py` | `0ae5f70232d4eb1419f5b23cf440c0e3569a35b57f9bf7d0e18fcee34219b3a5` |

`audit_encoding.py` independently reimplements the edge map, parent enumeration, subset representatives, exact cubes, and appended near counter. It does not import either supplied enumerator. `audit_symmetry.py` independently checks every physical clause image and classifies every auxiliary clause. Commands, both completed successfully:

```sh
python3 audit_encoding.py > audit-run.log
python3 audit_symmetry.py > symmetry-run.log
```

The detailed machine-readable results are `evidence/identity.json` and `evidence/symmetry.json`; every parent unit and every literal of both named cubes is in the former and in `evidence/named-cube-literals.json`. Run `./verify.sh` for the complete audit and both exporter comparisons. Its exporter log is `comparison/export-check.log`; final artifact hashes are in `SHA256SUMS`.

## 2. Exact parent and $F_{18}$ objects

### Parent 1500

Parent case 1500 is exactly

```text
shape = 555
A17 = {1,3,6,7,12}
C17 = {32,34,35,36,37}
D17 = {44,45,47,48,49}
```

Its 47 appended units are the four guards `11598,12076,12554,13032`, followed by the 43 signed colour-1 indicators from 17 to classes 0,2,3: positive on the three displayed sets and negative on their complements. There are no duplicate signs or variables. Consequently

```text
Z16 = {0,1,3,6,7,12,30,31,32,33,34,44,45,46,47,48}
Z17 = {0,1,3,6,7,12,32,34,35,36,37,44,45,47,48,49}
|Z16| = |Z17| = 16, |Z16 intersect Z17| = 12, |Z16 union Z17| = 20.
```

The root and $Z_{16}$ are derived from actual frozen positive units, not copied from prose. All four root edges from 0 to 16,17,18,19,20 are pinned in colour 1 in the row. The reconstructed parent is also byte-identical to the independently retained earlier parent object:

| object | variables | clauses | SHA-256 |
|---|---:|---:|---|
| `evidence/1500-parent.cnf` | 17847 | 169386 | `56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e` |

### Added near counter

For $x=18$, `near_split.py` appends at-most-13 on the 15 physical indicators from 18 to $Z_{17}\setminus\{0\}$. Since the root edge is already pinned colour 1, this is exactly **at most 14 shared vertices including root**. It uses 365 clauses and 182 fresh variables, precisely `17848..18029`; the frozen global counter already ends at 17847, so there is no collision.

The exact full $F_{18}$ (without a neighbourhood cube) is:

| object | variables | clauses | SHA-256 |
|---|---:|---:|---|
| `evidence/1500_x18-F18.cnf` | 18029 | 169751 | `ee7eecdfc71516bb00debdef3a575f6ff05c41618cadc3b6dca792004fada6f1` |

The finite counter semantics were checked at the true parameters $(15,13)$, not only at toy sizes. For all $2^{15}$ input assignments: the $32{,}752$ assignments of weight at most 13 have explicit prefix-count auxiliary models satisfying all 365 clauses; each of the 16 assignments of weight 14 or 15 is refuted by unit propagation alone. See `audit_encoding.py::check_near_counter_semantics`.

### The two requested cubes

Each cube has 43 indicators from 18, positive on its displayed $A,C,D$ and negative elsewhere. Their exact appended literals and the generated CNFs agree byte-for-byte with a fresh run of the original `near_split.py export`.

| case | exact $(A,C,D)$ | shared with $(17,16)$ | formula SHA-256 |
|---|---|---|---|
| far `0.0` | `{1,3,5,8,10}`, `{38,39,40,41}`, `{50,51,52,53,54}` | $(3,3)$ | `b6db08dcaee42e44a05b579e9ea2907f5a9170ba8684f71e302605f6bb142a7e` |
| near `199.62` | `{1,3,6,7,12}`, `{32,35,36,37}`, `{44,45,46,47,48}` | $(14,12)$ | `648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e` |

Both are `evidence/1500_x18_case<key>.cnf`, with 18029 variables and 169794 clauses. In `199.62`, $Z_{18}$ has 15 vertices including root, 14 shared with $Z_{17}$; hence the at-most-13 non-root counter is exactly tight. This is the intended boundary case, not the separate earlier placement encoding.

## 3. Frozen guard and auxiliary semantics

The frozen row has 135308 physical clauses and 34031 auxiliary clauses. `audit_symmetry.py` accounts for **every** auxiliary clause:

* 20106 degree-counter clauses in 28 guarded blocks. Exact clause-set regeneration with `python-sat 1.9.dev22` identifies five at-least-10 blocks on 31 physical inputs, ten at-least-14 blocks on 42 inputs, and thirteen at-least-14 blocks on 43 inputs. Each list is also exactly the dual `CardEnc.atmost` list on negated inputs with bound $n-k$ (including the final at-least-4/at-most-9 pair).
* For each class-1 vertex $v=17,\dots,29$, guard $g_v=11598+478(v-17)$ conditions 797 clauses exactly equal to `CardEnc.atleast(xs,14)`, where `xs` is the 43 colour-1 indicators from $v$ to the **non-root** vertices outside class 1. Each block has 406 counter auxiliaries and one guarded 72-literal support disjunction in addition.
* 13858 support-table clauses. Their physical vertices lie only in `1..15` and `17..29`.
* 67 final clauses exactly equal to at-least-4 on all 13 class-1 guards, using variables `17812..17847`.

Thus the four pinned parent guards really do impose at least 14 non-root colour-1 neighbours outside class 1. The earlier bound-10 blocks reflect already pinned positive inputs; they are not silently mislabelled sender guards.

## 4. Coverage and symmetry proof

### 4.1 Size split

For a genuine row colouring, let $S_j$ be a sender's colour-1 neighbours in root class $j\in\{0,2,3\}$. There is no colour-1 edge inside $S_j$ (a triangle through the sender), and no colour-$j$ edge inside it (a triangle through the root). The residual two-colouring on $S_j$ is triangle-free, so $|S_j|\le5$ by $R(3,3)=6$. The program also exhaustively checked all $2^{15}=32768$ two-colourings of $K_6$.

The guard therefore gives total size at least 14, with each part at most 5. The only size possibilities are

```text
(5,5,5), (4,5,5), (5,4,5), (5,5,4).
```

This proves the level-1/level-2 size restrictions: if $|A|=4$ then $C,D$ have size 5; if $|A|=5$ and $|C|=4$ then $D$ has size 5; if $|A|+|C|=10$ then $D$ may have size 4 or 5. No $(4,4,\cdot)$ branch exists. Class-0 sets range over all colour-1-free 4/5-subsets (90 and 11 respectively), with no symmetry identification.

### 4.2 Exact subset orbits

Write $T_C=\{35,\dots,43\}$ and $T_D=\{49,\dots,57\}$. At parent 1500,

```text
I_C = T_C intersect Z17 = {35,36,37}; O_C = T_C minus Z17 = {38,...,43}
I_D = T_D intersect Z17 = {49};       O_D = T_D minus Z17 = {50,...,57}.
```

For either class, an orbit under its stabilising group $\mathrm{Sym}(I)\times\mathrm{Sym}(O)$ is determined uniquely by

```text
(special subset retained, a = number selected in I, b = number selected in O).
```

The representative chooses precisely that special subset, the first $a$ elements of $I$, and the first $b$ elements of $O$. Its orbit has $\binom{|I|}{a}\binom{|O|}{b}$ elements; summing over all possible $b$ gives $\binom{14}{k}$. The script instead of relying only on this summation enumerates every 4/5-subset and checks its unique signature and actual orbit weight. Counts are 79/105 class-2 representatives and 57/63 class-3 representatives for sizes 4/5.

This also explains the named indices: `0.0` is the first $A$, first $C$ orbit and first $D$ orbit, with combined weight $\binom64\binom85=840$. Case `199.62` has $C$ obtained from one special plus all three $I_C$ vertices and $D$ equal to all five specials; its combined orbit weight is 1.

### 4.3 Model-preserving tail symmetry, including auxiliaries

It is not enough to call the tail vertices twins. The required transfer was checked as follows for every adjacent swap generating $S_9(35..43)\times S_9(49..57)$:

1. Each of the 135308 physical row clauses maps to another physical row clause. There were 2164928 successful image checks. Pinned units and triangle clauses are therefore preserved.
2. Every degree guard and guard variable is fixed, and the complete physical input set of every degree block is invariant. Its cardinality is unchanged. The exact sequential-counter semantics supplies an existential auxiliary assignment after permutation: the standard prefix-count state satisfies the encoder at/below the bound, while a violating count is impossible; at-least is the dual at-most statement on negated inputs. No naive renaming of auxiliary numbers is being assumed.
3. Every support clause is literally fixed, because its physical endpoints avoid both tails. The final at-least-4 counter is unchanged.

Hence these permutations preserve row satisfiability with existential auxiliaries, not merely the edge skeleton. Restricting to $I/O$ permutations also preserves the 47 parent units as a signed set and preserves the $F_{18}$ near-counter input set. The same prefix-count extension argument handles that fresh counter. Under such a permutation, an arbitrary $C,D$ cube maps to its representative's cube by definition.

**Theorem (split coverage for this fixed parent).** If a level-1 $(A,C)$ cube is UNSAT, it excludes every compatible $D$. If it is split, the level-2 $D$ representatives exhaust all compatible $D$ supports up to a model-preserving symmetry of the entire row + parent + near-counter formula. Therefore an UNSAT certificate for every required representative, together with this semantic symmetry argument, covers all physical support assignments of $F_{18}$. This is not an assertion that a lone DRAT file by itself certifies symmetry, nor a settlement of the different $18/19/20$ class-1 swap.

As counts, 11474 level-1 representatives stand for

$$11\bigl(\binom{14}{4}+\binom{14}{5}\bigr)+90\binom{14}{5}=213213$$

$A,C$ assignments, matching Update 7. This is **not** the complete $A,C,D$ weight. Including $D$, the exhaustive split stands for

$$11\left[\binom{14}{4}\binom{14}{5}+\binom{14}{5}\left(\binom{14}{4}+\binom{14}{5}\right)\right]+90\binom{14}{5}^2=448896448$$

physical support assignments. Splitting every level-1 representative would produce 788697 level-2 representatives; refuted level-1 cubes legitimately avoid their $D$ successors.

## 5. Audit of all 154 JSON records

All 154 keys are unique valid level-2 keys. For each one, the reconstructed $i,j$ enumeration position gives exactly the JSON's $A,C,D$ triple, and recomputation gives exactly both shared counts. The JSON contains only `key,A,C,D,seconds,shared_with_17,shared_with_16`; seconds range from 300.00 to 300.07. It has no DRAT identity, proof verification, satisfiability verdict, or completed-cover ledger.

Using the update's natural definition `near` iff $A\subseteq M=\{1,3,6,7,12\}$:

| claim | independently recomputed result |
|---|---|
| near / far count | 144 / 10 |
| all near $A\subseteq M$ | yes, by definition and exhaustive check |
| near shared-with-17 range | 10..14 |
| near shared-with-16 range | 10..16 |
| near $Z_{18}\subseteq Z_{16}\cup Z_{17}$ | 49 records |
| near exact copy of 16 | exactly one, key `367.119` |
| far shared-with-17 range | 1..3 |
| far shared-with-16 range | identical to shared-with-17 |
| far class-2 supports | exactly `{38,39,40,41}` or `{38,39,40,41,42}` |
| far class-3 support | exactly `{50,51,52,53,54}` in all ten |

All far $C,D$ vertices therefore lie outside both $Z_{16}$ and $Z_{17}$ as claimed. The far records have six $(5,4,5)$, three $(4,5,5)$, and one $(5,5,5)$ shape. Near shapes are respectively 49 $(5,4,5)$, 50 $(4,5,5)$, 39 $(5,5,4)$, and six $(5,5,5)$.

The complete $(s_{17},s_{16})$ histogram is retained in `evidence/identity.json`. Its three far bins are $(1,1):3$, $(2,2):2$, $(3,3):5$. The other 17 bins sum to 144.

The rounded percentage $29716/(29716+154)=99.4844\%$ explains the prose's 99.5%, but only as an unweighted ratio of reported terminal case counts. It is not a model-weighted exclusion proportion. The attachment does not include the reported 29716 DRAT certificates or the original `.jsonl` ledger, so their number, verification status, and exact residual coverage cannot be locally certified here. Nor can unknown/timeouts be promoted to UNSAT: in particular the stated 3000-second near UNKNOWN and old 2230-second far proof-free result are not independently replayed closures.

## 6. Different earlier 50-literal positive-placement object

The earlier object in `results/k58-case1500-positive-branch-2026-12-01` was independently decompressed and parsed during this audit:

```text
SHA256 4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441
p cnf 19254 172256
```

Its first 169386 clauses are exactly my reconstructed parent. It then has 50 distinct **positive placement units**, followed by a 2820-clause outside-union D layer. It has neither the 365-clause at-most-13 $F_{18}$ near counter nor the 43 signed neighbourhood units of `199.62`. Its certified positive placement result therefore must not be reused as a proof of the near/far cube, and its residual is a different exact object.

## 7. What a closure still requires

1. A complete independently replayed UNSAT DRAT for every remaining exact representative, including near `199.62` and far `0.0`; UNKNOWN, SAT-striped/incomplete proofs, resource limits, and remote reports do not count.
2. The actual verified evidence for all other reported terminal representatives (the claimed 29716), or a fresh independently checked refutation of them. The 154-record JSON cannot prove that there are exactly 154 unresolved branches.
3. Assembly over the complete level-1/level-2 residual, using the tail-orbit model transfer proved above and retaining exact formula/proof hashes.
4. To conclude **parent 1500**, additionally: a verified full class-1 symmetry proof for $F_{18},F_{19},F_{20}$ including every guard, support table and auxiliary counter; or two unconditional refuted $F_x$ formulas together with the accepted Lemma-D chain; or the full Theorem-C route. Completing $F_{18}$ alone without the not-yet-settled class-1 symmetry does not automatically close the parent.
5. Even a parent closure must then be inserted into the larger case/frozen-cover provenance chain before any global count or Ramsey statement changes.

No long solver was launched in this direction.
