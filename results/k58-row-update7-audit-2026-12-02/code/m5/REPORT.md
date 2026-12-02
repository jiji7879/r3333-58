# Exact F18/F19/F20 symmetry audit — parent 1500

## Verdict

**The symmetry consequence is valid as a two-way existential model equivalence.** For every permutation of vertices 18, 19 and 20, a satisfying assignment of one exact branch formula gives a satisfying assignment of the corresponding permuted branch formula, including its level-2 cube. Consequently, a genuinely complete UNSAT proof of F18 also gives mathematical UNSAT of F19 and F20.

This is **not** established by the naïve claim that one renaming of all literals maps every CNF clause to a clause. The natural edge/sender-block renaming misses clauses in two order-dependent sequential-counter regions. Those regions must be regenerated from their unchanged cardinality semantics. The executable audit checks every other clause exactly.

No near/far formula was solved here, so this is not a new UNSAT result or a parent closure by itself. Also, this argument is not a licence to rename F18 DRAT bytes naïvely and call the result an independently checked DRAT proof of F19/F20.

## 1. Exact objects

The frozen input is

```
research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf
SHA256 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
p cnf 17847 169339
```

Edge variables are independently reconstructed by

```
edges = itertools.combinations(range(58), 2)
var(x,y,c) = 4*index(min(x,y),max(x,y)) + 1 + c,   c=0,1,2,3.
```

Parent case 1500 was independently located in the sender enumeration as

- shape `555`;
- 17's class-0 set `(1,3,6,7,12)`;
- class-2 set `(32,34,35,36,37)`;
- class-3 set `(44,45,47,48,49)`.

Thus its sorted non-root support is

```
Z = (1,3,6,7,12,32,34,35,36,37,44,45,47,48,49).
```

For `x = 18,19,20`, the exact whole-branch formula is

```
F_x = row.cnf
      + the four true guard units 11598,12076,12554,13032
      + 43 positive/negative colour-1 pins at vertex 17
      + Sinz at-most-13 on {var(x,z,1) : z in Z, z increasing}.
```

The last addition has 365 clauses and fresh variables 17848–18029 inclusive. There is no collision with row variables. The header is `p cnf 18029 169751`; a level-2 cube adds 43 units, giving 169794 clauses. The root edge of every class-1 vertex is pinned colour 1, so at most 13 on non-root `Z` is precisely at most 14 when the common root is counted.

The exact parent formulas are included in this directory:

| formula | bytes | SHA256 |
|---|---:|---|
| `1500_x18_parent.cnf` | 3262508 | `ee7eecdfc71516bb00debdef3a575f6ff05c41618cadc3b6dca792004fada6f1` |
| `1500_x19_parent.cnf` | 3262508 | `6aade2765484f5edc6684b3c5e190389659912b6dbff300a87d1b7d76edc368a` |
| `1500_x20_parent.cnf` | 3262508 | `c0a6a2c181ea71f825e6cb1ad6ed3a10dfb2d543360c651af0eacea7b2f74ac9` |

The script also hashes, without needing to retain, all x=18/19/20 versions of the two active cubes. In particular:

| formula | SHA256 |
|---|---|
| x18, near 199.62 | `648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e` |
| x19, near 199.62 | `b9123c394dc0e5aa131f1fea7b2dfeb056ec07f0a1a0198022721367e9b34bce` |
| x20, near 199.62 | `b48751d963b7d45dd60edce1994f7318a6acb5c5f7db14e24c161d4e6f1565d7` |
| x18, far 0.0 | `b6db08dcaee42e44a05b579e9ea2907f5a9170ba8684f71e302605f6bb142a7e` |
| x19, far 0.0 | `bc7f07eb1ec3ec8ee4a6c33e7c38d8dfe302b3ce733c129baf0747f837a3d4b7` |
| x20, far 0.0 | `48a9a1f70dba365b7c30626ff53dea8e93eb6532a26d2a0fb34a8812c01b7161` |

These x18 hashes and the whole F18 hash independently match m1's `evidence/identity.json`; the near hash also matches m2's `near_manifest.json`, and the far hash matches m3's `identity.json`. The near/far serialisations have 3262834 bytes.

## 2. Complete auxiliary-clause accounting

Clause indices below are zero-based within the CNF body. The audit covers all 169339 clauses; it does not stop at positive pins or a 1-WL test.

1. **Indices 0–135307: edge-only clauses.** Every literal has absolute variable at most 6612. Their clause set is invariant under every tested permutation.
2. **Indices 135308–145052: 15 class-0 guarded degree counters, 9745 clauses.** Each block regenerates exactly, in order, as `-guard` prepended to `CardEnc.atleast`. For the five vertices `{1,3,6,7,12}`, constant simplification leaves 31 candidates, bound 10, 210 auxiliary variables and 409 clauses. For each of the other ten class-0 vertices it leaves 42 candidates, bound 14, 392 auxiliary variables and 770 clauses. The guards occupy 6613–11205 with the exact per-vertex boundaries recorded in `receipt.json`.
3. **Indices 145053–169271: 13 complete sender blocks, 1863 clauses each.** For sender `v`, `g_v = 11598 + 478(v-17)`. The first 797 clauses are exactly `-g_v` prepended to `CardEnc.atleast` on its 43 colour-1 non-root, outside-class-1 inputs, bound 14, using 406 counter variables. The remaining 1066 clauses are the support-selector clauses, using variables through `g_v+477`.
4. **Indices 169272–169338: global sender counter, 67 clauses.** This is exactly `CardEnc.atleast([g_17,...,g_29],4,top_id=17811)`, with auxiliary variables 17812–17847.

The accounting identity is `135308 + 9745 + 13*1863 + 67 = 169339`. There are no unexamined row auxiliaries.

## 3. What the literal renaming does—and does not do

Let `sigma` permute 18,19,20 and fix every other vertex. The natural candidate map `hat(sigma)`:

- maps every edge literal `var(u,v,c)` to `var(sigma(u),sigma(v),c)`, preserving sign;
- for each sender `v=17..29`, translates its entire private interval `[g_v,g_v+477]`, offset by offset, to `[g_sigma(v),g_sigma(v)+477]`;
- initially leaves all class-0 and global-counter auxiliary variables fixed;
- leaves the appended F_x counter variables 17848–18029 fixed.

For **all five non-identity permutations**, exact canonical clause comparisons prove:

- zero mismatches in the entire edge-only prefix;
- zero mismatches in every one of the 13 complete sender blocks, including their support tables;
- zero mismatches in the set of 47 parent units;
- zero mismatches in all 365 appended at-most-13 clauses (indeed their ordered regenerated clause lists agree);
- zero mismatches in all 43 positive and negative cube units, for both near 199.62 and far 0.0, when x is moved to `sigma(x)` with the same A,C,D support.

The four true guard units are preserved **as a set**, with guards of swapped vertices permuted among themselves. All 43 pins at 17 are fixed pointwise. “Every pinned literal is individually fixed” would be an incorrect stronger description for twin-related row/guard units.

The residuals of the naïve full-row map are exactly:

| permutation | class-0 counter residuals | global counter residuals | total | all other regions |
|---|---:|---:|---:|---:|
| (19 20) | 125 | 7 | 132 | 0 |
| (18 19) | 95 | 5 | 100 | 0 |
| (18 19 20) | 165 | 9 | 174 | 0 |
| (18 20 19) | 165 | 9 | 174 | 0 |
| (18 20) | 110 | 6 | 116 | 0 |

Thus simple “rename the positive pins” reasoning, and the natural fixed-auxiliary clause map, are insufficient. I do not claim to have ruled out every conceivable alternative literal automorphism; no such claim is needed for the model theorem below.

## 4. Model-equivalence proof, including every counting guard

For any sequential encoding `E_atleast(u_1,...,u_m;b)` regenerated above, use its defining projection property:

```
an input assignment has an auxiliary extension satisfying E_atleast
iff at least b of its input literals are true.
```

This is proved by the usual prefix-count induction on `m` (the auxiliary variables record capped prefix counts); the final counter clauses impose the requested rank. In particular, permuting input positions does not change the *existence* of a satisfying auxiliary assignment, even though it need not map the encoding's clauses literally. As a supplement, the audit exhaustively checked every input and every auxiliary assignment for all at-least counters with `n<=6`, all allowed bounds. It similarly checked the independent Sinz at-most implementation for all `n<=5` and all bounds: 900 input-assignment tests in total. The arbitrary-size transfer uses the induction, not extrapolation from these toy tests.

Take a satisfying assignment `alpha` of F_x (with either cube or no cube). Construct `beta` for F_sigma(x) as follows.

1. On edge variables and all complete class-1 sender blocks, apply `hat(sigma)`. Section 3 shows that every clause in these regions is satisfied. This includes the four true sender guard units, 17's fixed colour-1 support, every support selector, and the sender-specific at-least-14 guards.
2. For each class-0 counter, keep its guard value, keep its edge transformation from step 1, and **choose fresh counter auxiliaries**. The full, unsimplified colour-0 neighbour sum is merely permuted by `sigma`; positive/negative pinned simplifications are correspondingly preserved. Therefore its bound is true in `beta` exactly as in `alpha`, and the projection property supplies an auxiliary extension. No literal invariance of this network is assumed.
3. For the final global counter, **choose fresh auxiliaries 17812–17847**. The 13 guard values are only permuted, so at least four are true in `beta` exactly as in `alpha`. (Under parent 1500, guards 17–20 are in fact all true.) The projection property again supplies the extension.
4. Keep the appended at-most-13 auxiliaries under the exact literal map already checked in Section 3. Apply the same map to the 43-literal cube if present.

Every variable belongs to exactly one of these treatments, so `beta` is a complete satisfying assignment of the target formula. Applying the same construction with `sigma^-1` proves the converse. Hence

```
F_x (plus cube) is satisfiable
iff F_sigma(x) (plus the sigma-image cube) is satisfiable.
```

This is stronger than what is needed for UNSAT transfer and covers the entire S3 on `{18,19,20}`.

## 5. Scope for parent closure

If—and only if—a complete, verified F18 UNSAT cover is assembled, this result transfers mathematical UNSAT to F19 and F20. It also maps each exact near/far level-2 cube, so no positive/negative pin is omitted from that statement.

The remaining chain is separate:

1. The 154 open records and the long near/far runs are not themselves a full F18 proof. The previously reported 29716 branch proofs must be present, identified and checked along with every remaining case, and the case/orbit split must be covered.
2. A refutation of F_x excludes the counter side, forcing at least 14 shared non-root neighbours in any surviving parent model, hence at least 15 with the common root. Applying Theorem C/Lemma D and justifying the earlier reduction to parent case 1500 are existing but distinct prerequisites.
3. My proof is a semantic symmetry theorem, not a byte-renaming DRAT certificate. If a policy requires every transferred branch to have its own replayed DRAT object, additional derivation/replay work is required. No such extra certificate is claimed here.

## 6. Reproduction

From this member directory:

```
python3 symmetry_audit.py > audit_stdout.json
```

Final run: exit 0, 6.48 seconds, 101180 KiB maximum RSS, Python 3.12.14, python-sat 1.9.dev22. The script asserts the frozen-row SHA, exact-regenerates every counter, checks all five permutations, tests both cubes and all parent units, independently reconstructs case index 1500, and emits `receipt.json`. No SAT/SMT solver, DRAT checker, long search, or tracked repository file modification was used. `RUN.txt` records versions, resource use and final artefact hashes.
