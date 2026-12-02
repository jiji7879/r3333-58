# Independent near-core structural audit (m8)

## Outcome and scope

This report establishes two separate results.

1. **Case 199.62 really does force a critical catalogue arm at vertex 18.** The argument also covers the previously unstated case in which the edges from 18 to 16 and 17 have the **same** colour. In the distinct-colour case there are exactly three numerical slack profiles, sharper than the prose in UPDATE 7 §4. The forced 15/16-vertex class is a triangle-free **three-colouring**, so the existing `classified_15` and `classified_16` have the right scope.
2. **UPDATE 7 §4 is not correct as a statement about all 144 near records.** Exactly 49 have `Z18 ⊆ Z16 ∪ Z17`. Degree-cap arithmetic forces some critical class in 108 of the 144, but the other 36 have explicit local no-critical-class models satisfying all endpoint partitions, passive-bin bounds, refined disjointness, and union slack. These are **finite arithmetic witnesses, not global colourings, SAT models, or refutations**.

No solver was run. No CNF closure, parent closure, cover, or transfer claim follows from this report.

## Exact inputs and notation

The frozen row used for direct unit/support checks is

- `research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf`
- SHA256 `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`.

The record source is `.scratch/k58-row-update-7/K58-row-update-7/1500_x18.open.json`, SHA256 `b11e0ebfd9a402aa7e37e735a7e41ab20310d27f00fa96cbabe3d9c5e0bb9e31`.

Take colour `c = 1`, `x = 18`, and write `Zv = N_1(v)`, including the root 0 when applicable. Direct parsing of the frozen row gives the positive colour-1 pins at 16; parent 1500 and record 199.62 give

```text
Z16 = {0,1,3,6,7,12,30,31,32,33,34,44,45,46,47,48}
Z17 = {0,1,3,6,7,12,32,34,35,36,37,44,45,47,48,49}
Z18 = {0,1,3,6,7,12,32,35,36,37,44,45,46,47,48}
```

Consequently, independently of the attachment's summary fields,

```text
|Z16| = |Z17| = 16, |Z18| = 15
|Z16 ∩ Z18| = 12, |Z17 ∩ Z18| = 14
W = Z16 ∪ Z17 ∪ Z18 = Z16 ∪ Z17, |W| = 20
Z16 \ Z18 = {30,31,33,34}
Z17 \ Z18 = {34,49}
O = (Z16 ∪ Z17) \ Z18 = {30,31,33,34,49}, |O| = 5.
```

The 57 edges at 18 therefore split into degrees `15` in colour 1 and a total of `42` in colours `0,2,3`.

## Endpoint partitions used throughout

Let `p` be joined to `x` in a colour `d ≠ 1`. If the other two colours besides `1,d` are `e,f`, then triangle-freeness partitions `N_d(x)` into

```text
{p}, Qp = N_d(x) ∩ Zp,
Ep = N_d(x) ∩ N_e(p), Fp = N_d(x) ∩ N_f(p).
```

Indeed, no other `r ∈ N_d(x)` can have `col(p,r) = d`. Every edge inside `Ep` avoids both `d` (common neighbour x) and `e` (common neighbour p), and similarly for `Fp`. Thus each is a triangle-free two-coloured clique and has size at most 5 by `R(3,3) = 6`. Writing `up = |Ep|`, `vp = |Fp|` gives the exact identity

```text
deg_x(d) = 1 + |Qp| + up + vp ≤ 11 + |Qp|.
```

Also `Qp ⊆ Zp \ Zx`. If `p,q` occur in **different** colour classes at `x`, their `Q` parts are disjoint because a vertex cannot lie in two different neighbourhoods `N_d(x)`, `N_e(x)`. This is the only overlap aggregation needed below; it avoids adding separate coarse outside-set bounds.

A size-five `Ep` or `Fp` is not merely “near-extremal”: equality in `R(3,3)` on five vertices makes the two colour graphs complementary 5-cycles.

## Complete slack analysis of 199.62

### A. The sender edges have distinct colours

Put `d = col(18,16)`, `e = col(18,17)`, with `d ≠ e`, and let `f` be the third non-1 colour. Set

```text
a = |Q16|, b = |Q17|, t = a+b
δ16 = (5-u16)+(5-v16), δ17 = (5-u17)+(5-v17).
```

The two `Q` parts are disjoint subsets of the five-point set `O`, so `t ≤ 5`. The exact endpoint identities and the degree partition give

```text
deg18(d)+deg18(e) = 22 + t - δ16 - δ17
deg18(f) = 20 - t + δ16 + δ17.
```

The unselected class is itself a triangle-free three-coloured clique, so `deg18(f) ≤ 16` by `R(3,3,3) = 17`. Integrality then leaves **exactly** the following three possibilities:

| `deg18(f)` | `t = a+b` | `δ16+δ17` | `deg18(d)+deg18(e)` |
|---:|---:|---:|---:|
| 15 | 5 | 0 | 27 |
| 16 | 4 | 0 | 26 |
| 16 | 5 | 1 | 26 |

The file `near_core_audit.py` independently enumerates all assignments on the five points of `O` and all passive-bin totals; it finds exactly these profile types and no other. Its profile examples have respective active/passive degree triples `(15,12,15)`, `(15,11,16)`, and `(14,12,16)`.

In particular:

- If `deg18(f) = 15`, all four passive bins have size 5 and `Q16 ∪ Q17 = O`.
- If `deg18(f) = 16`, either all four bins have size 5 and `t=4`, or exactly one bin has size 4, the other three have size 5, and `t=5`.

This makes the attachment's “slack one / near-extremal pentagons” statement precise and handles all boundary cases.

### B. The sender edges have the same colour

This case is not covered by the wording of UPDATE 7 §4, but it needs no centre rotation here. If both edges have colour `d`, the endpoint bound at partner 17 gives

```text
deg18(d) ≤ 11 + |Q17| ≤ 11 + |Z17 \ Z18| = 13.
```

The other two non-1 degrees consequently sum to at least `42-13 = 29`. Since each is at most 16, at least one is 15 or 16. Degree-cap arithmetic permits only the unordered degree pairs `{16,16}`, `{15,16}`, `{14,16}`, `{15,15}`, `{13,16}`, or `{14,15}`, according to the common-class degree; only the existence of a 15/16 class is needed below.

Hence **every** good-colouring model of the stated 199.62 local hypotheses has an explicitly selectable non-1 colour class of size 15 or 16 at vertex 18. There is no same-colour escape.

### C. Why this is the existing catalogue, plus a stronger local regularity fact

If `N = N_f(18)` has 15 or 16 vertices, no edge internal to `N` has colour `f`, since that would form a monochromatic triangle with 18. The induced edge colouring is therefore a triangle-free colouring in the other **three** colours. After choosing a bijection with `Fin 15` or `Fin 16`, it is precisely an input to the live declarations `K58.classified_15` or `K58.classified_16`. It is isomorphic, allowing a colour permutation, of one of their two actual templates. This is not a two-colour `R(3,3)` catalogue assertion.

There is also useful rigidity that does not invoke the catalogue at all. Fix `y ∈ N` and let its three internal colour degrees be `r0,r1,r2`. Each internal monochromatic neighbourhood has no edge of its own colour (common neighbour y) or `f` (common neighbour 18), hence is two-coloured triangle-free and has at most five vertices. Therefore

- if `|N| = 16`, then `r0+r1+r2=15`, forcing `(r0,r1,r2)=(5,5,5)`;
- if `|N| = 15`, then the sum is 14, forcing a permutation of `(5,5,4)`.

These numerical assertions and all three slack profiles are kernel-checked in `SlackArithmetic.lean`; the compilation log is `slack_arithmetic.check.txt`. The printed axiom lists contain only `propext`, `Classical.choice`, and `Quot.sound`, not `sorryAx`.

## A sound finite splitting scheme for 199.62

Before choosing supports, the following 24 colour/size guards are exhaustive at vertex 18:

- **Six** ordered pairs `(d,e)` of distinct colours from `{0,2,3}` for `(col(18,16),col(18,17))`; `f` is determined, and its exact degree is 15 or 16.
- **Three** choices of a common sender-edge colour `d`; choose either of the other two colours as the certified large colour, and choose exact size 15 or 16.

For each guard, a finite catalogue placement means choosing a support `N ⊆ V\{18}` of the prescribed size, prescribing the colour from 18 to every vertex (inside and outside `N`, since the degree is exact), and then choosing:

1. one of the two catalogue templates;
2. a vertex bijection from `N` to `Fin 15` or `Fin 16`;
3. a permutation identifying the three permitted palette colours with the template colours;
4. every internal edge colour according to that embedding.

`classified_15/16` prove case-completeness of this mathematical split. One may stop after support/degree or regularity constraints; the full template placement is not mandatory. No claim is made that the unreduced support enumeration is cheap, that twin-orbit reduction has already been implemented here, or that these guards have produced a CNF refutation.

An alternative, centre-rotating split works for all 49 subset records: three class-1 vertices have some centre seeing the other two in different non-1 colours. At such a centre, refined two-partner aggregation over a union `U` gives inactive degree at least `35-|U|`; thus `|U|≤20` forces size at least 15. This is not needed for the fixed-centre 199.62 argument above.

## Delimiting evidence for the whole near family

The statement “in the near family, 16, 17 and 18 have colour-1 neighbourhoods inside one 20-point set” is false for most shipped near records. The audit recomputes supports rather than trusting the prose:

- 144 near and 10 far records;
- 49 near records have `Z18 ⊆ Z16 ∪ Z17`, hence union size 20;
- 95 near records have one additional point, hence union size 21;
- 108 near records force **some** non-1 class of size at least 15 by exact same/distinct colour degree-cap arithmetic;
- the remaining 36 near records do not have that consequence from the stated incidence/degree invariants.

The 108-count uses the following test. Put `z=|Z18|`, `s16=|Z16∩Z18|`, `s17=|Z17∩Z18|`. The single-endpoint bounds and `|Z16|=|Z17|=16` imply active-degree caps `27-s16` and `27-s17`; in the same-colour case their common active class has the smaller cap. If all three non-1 degrees were at most 14, their totals could not exceed

```text
min(14,27-s16) + min(14,27-s17) + 14       (distinct case),
min(14,27-s16,27-s17) + 14 + 14            (same case).
```

If both expressions are below `57-z`, a critical class is forced. A second, separately coded exhaustive integer check reproduces all 154 feasibility flags and the count 108.

### Explicit reconstruction at exceptional record 199.58

For 199.58, the record has `z=15`, `s16=11`, `s17=13`, and its extra point 50 makes the three-neighbourhood union size 21. The relevant outside sets are

```text
Z16\Z18 = {30,31,33,34,45}
Z17\Z18 = {34,45,49}.
```

For distinct sender-edge colours, take

```text
Q16 = {30,31,33},  Q17 = {34,45,49}
all four passive bins of size 5.
```

These parts are disjoint. The two active degrees are `1+3+5+5=14`, and the third degree is `42-14-14=14`. The refined two-partner sum is exactly `28=22+6`, and the 21-point union satisfies Lemma D's lower bound 19. For common sender-edge colour, the saved witness instead uses `Q16={30,31,33,34,45}`, `Q17={34,45,49}`, passive bins `(3,5)` at 16 and `(5,5)` at 17. Both endpoint decompositions give common degree 14, and the other degrees can be `14,14`.

The audit found analogous **same-colour and distinct-colour** local endpoint witnesses for every one of the 36 exceptional near records. All 72 are saved in `near_core_arithmetic.json` and passed the independent verifier. Thus no proof strategy based solely on these supports, Lemma D endpoint cardinalities, passive-bin caps, refined disjointness, and colour-degree totals can claim a 15/16 catalogue class on all 144 near cases. Additional edge-colouring information is indispensable on those 36. This does not show that any original CNF record is satisfiable; global triangle and catalogue constraints may still exclude every local witness.

## Reproduction and evidence files

Run from the repository root:

```bash
python3 .ultramath/smx5jyx8o/m8/near_core_audit.py \
  .scratch/k58-row-update-7/K58-row-update-7/1500_x18.open.json \
  --json .ultramath/smx5jyx8o/m8/near_core_arithmetic.json
python3 .ultramath/smx5jyx8o/m8/independent_check.py \
  .scratch/k58-row-update-7/K58-row-update-7/1500_x18.open.json \
  .ultramath/smx5jyx8o/m8/near_core_arithmetic.json \
  --row research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf
cd .ultramath/smx5jyx8o/m8 && lean SlackArithmetic.lean
```

Observed checker results:

```text
records=154 near=144 far=10; near subset-W=49
near forced by exact degree-cap arithmetic=108; refined local no-large-class witnesses=36
199.62 profiles: (15,5,0), (16,4,0), (16,5,1)
PASS: independently exhaustive cap feasibility for all 154 records
PASS: all 72 saved no-large-class endpoint witnesses (36 near x 2 relations)
PASS: input record hash and frozen-row hash
```

Evidence hashes (SHA256):

```text
b746abfeb23b2f2b0ac4309f4464c5a27a0e65f4c7ce3a2ea3a8aae20c21efd4  near_core_audit.py
9fe22633fe775bd1c8f5887878aefc10121a0d4ed8229733709b011f061eee68  near_core_arithmetic.json
27122afeb3f27e91b2d53c0a289dc97bf267b1f045b394cff81bb695fd6428f9  independent_check.py
1b84c0226488544895e060aeb9dcba219d353cf345da479b79049944ff0b5031  independent_check.log
dc7f3075214062b8adcc4d00e6e61a59318b8f199cb72d2a785f210c4456d883  SlackArithmetic.lean
d168d3a7d62f78eb27cb6534d583e7d84e343eab97bd5397abdc4bdb9d17ab7e  slack_arithmetic.check.txt
```

Known limit: the graph-to-cardinality derivation and the case-completeness argument are given explicitly above, while the standalone Lean file kernel-checks their numerical cores, not the entire CNF semantics. The script validates finite arithmetic witnesses only. Both distinctions are intentional; neither is presented as a solver proof or a parent-level advance.
