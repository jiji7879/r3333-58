# m4 — conditional fixed24 colour reduction: construction blocked

## Outcome

**No sound colour-permutation reduction of the exact 24-formula near cover was found, and no reduced CNF was emitted.** The abstract guards do have just two $S_3$ orbits, which would suggest retaining guards 0 and 2 with both U and T (four formulas). However, every nonidentity permutation of the accepted generator's non-1 colours sends every actual near-base model outside the near base. The obstruction is already in frozen host-edge root units, before catalogue auxiliaries, U/T template symmetries, or solver behaviour matter.

Thus the four-formula list is **not a validated branch-representative cover**. The accepted 24-formula construction remains the last supported cover. This report does not claim that no smaller cover could be proved by some unrelated argument; it disproves the proposed pure-palette model-transfer justification. No near model, SAT/UNSAT verdict, or hardness conclusion was obtained.

All colour numbers below are the exact generator/CNF zero-based coordinates: `NON1 = (0,2,3)`, with colour 1 fixed.

## 1. Exact objects and read-only checks

The independent checker `obstruction_gate.py` reads but never modifies the accepted inputs. It verifies:

| object | checked identity / structure |
|---|---|
| frozen row | SHA-256 `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`; 17,847 variables; 169,339 clauses |
| exact near base $B$ | row + 47 parent units + 365 Sinz clauses + 43 cube units; 18,029 variables; 169,794 clauses; SHA-256 `648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e` |
| accepted fixed24 manifest | SHA-256 `98719cdbfee0af367cc475695d5833b5b280cd77b85e8174d1934b6304ace4b9`; 12 guards × U/T |
| existing guard-0/U CNF | `.ultramath/smx5jyx8o/m6/near199_62_fixed00_U.cnf`; SHA-256 `cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f`; 18,629 variables; 350,111 clauses |

For guard-0/U, the checker additionally compares all 169,794 near-base clause lines as an exact prefix, checks the two orientation units `[3173]` and `[3333]`, counts 180,315 subsequent embedding clauses, and observes all and only the 600 fresh variables 18030–18629. All 24 manifest records have 40 eligible hosts, fresh variables 18030–18629, top 18,629, and 350,111 clauses.

The appended near suffix is fixed literal-by-literal by every tested palette permutation: its host-edge literals all use fixed colour 1, and support/private/counter variables are unchanged. This makes clear that the obstruction is not an omitted parent unit, Sinz clause, or near-cube pin. It lies in the frozen row itself.

## 2. The abstract guard quotient (necessary but insufficient)

The exact guard orbits computed from the manifest are:

| pattern | guards | representative |
|---|---:|---:|
| rainbow, six ordered pairs $(d,e,f)$ | 2, 3, 4, 7, 8, 9 | guard 2: $(0,2,3)$ |
| equal sender colours, six triples $(a,a,f)$, $a\ne f$ | 0, 1, 5, 6, 10, 11 | guard 0: $(0,0,2)$ |

For the second orbit there is no hidden third case. If $(a,a,f)$ and $(a,a,b)$ are the two alternatives at fixed $a$, swapping $f$ and $b$ while fixing $a$ identifies them. Consequently an abstract filter would retain manifest branch indices 0, 1, 4, 5, namely `(guard 0,U)`, `(guard 0,T)`, `(guard 2,U)`, and `(guard 2,T)`.

The m2 audit independently finds the same orbits and gives a conditional gadget transfer. In particular, the local palette need not give a literal gadget automorphism; `K58.palette_15` instead supplies a template-vertex permutation, allowing fresh M-variable values while retaining U or T, membership, injectivity, and both host orders. That conditional work does **not** overcome the base failure below. Host membership uses colour $f$ and orientation units map as expected, but the transformed host assignment must still satisfy the unchanged near base.

No files from this conditional filter were generated.

## 3. Exact semantic obstruction

Let $\pi$ permute colours 0, 2, 3 and fix colour 1. Its action on every host-edge variable is

$$v_{uv}^{c}\longmapsto v_{uv}^{\pi(c)},$$

with signs preserved and non-edge variables initially left unchanged. Exact-one and monochromatic-triangle clauses are colour-symmetric, but the frozen row also literally pins every root edge:

| vertices $v$ | pinned $\operatorname{col}(0,v)$ | example positive unit |
|---|---:|---:|
| 1–15 | 0 | `[1]` at $v=1$ |
| 16–29 | 1 | `[62]` at $v=16$ |
| 30–43 | 2 | `[119]` at $v=30$ |
| 44–57 | 3 | `[176]` at $v=44$ |

Choose any nonidentity $\pi$, a moved colour $c\in\{0,2,3\}$, and a vertex $v$ in root class $c$. Put $x=v_{0v}^{c}$ and $y=v_{0v}^{\pi(c)}$. Then:

1. $[x]\in B$, because it is a frozen root unit;
2. $[y]\in\pi(B)$, because it is the image of $[x]$;
3. $[\neg x,\neg y]\in B$, because it is an exact-one-colour clause on the same edge, and $\pi(c)\ne c$.

These three clauses are jointly inconsistent. Hence **$B\wedge\pi(B)$ has no host assignment at all** for any of the five nonidentity permutations. This is stronger than observing that $\pi(B)$ has a different byte serialization or different sequential-counter clauses.

If $G$ satisfies the exact near base, pure recolouring gives $\operatorname{col}_{\pi(G)}(0,v)=\pi(c)\ne c$, so $\pi(G)$ violates the unchanged positive root unit $[x]$. Thus the palette action sends every near model outside `Near`, non-vacuously as a map (without needing to know whether `Near` is SAT or UNSAT). Re-extending Sinz, support, or catalogue auxiliaries cannot repair a contradiction consisting only of host-edge units and a host-edge binary clause.

This also separates three often-confused statements:

- **Literal automorphism:** false; for example a moved positive root unit does not occur as a positive unit in $B$.
- **Existential equisatisfiability of the separately renamed formulas $B$ and $\pi(B)$:** irrelevant and insufficient. Variable bijections preserve satisfiability, but a branch quotient needs a model of the *unchanged* $B$ on both sides. Here $B$ and $\pi(B)$ cannot even share a host assignment.
- **Mathematical orbit coverage by permuting an arbitrary near model:** false, by the displayed root unit. Merely permuting the two orientation units and rebuilding the template gadget does not restore it.

## 4. Explicit omitted-member comparison

Take omitted rainbow guard 3, $(d,e,f)=(0,3,2)$, and swap colours 2 and 3. Its orientation units map exactly to proposed representative guard 2, $(0,2,3)$:

```text
source guard 3: [3173] [3336]
mapped target guard 2: [3173] [3335]
```

But the same permutation gives the unrepaired frozen-base core

```text
B:       119 0
pi(B):   120 0
B:      -119 -120 0
```

Here 119 is `var(0,30,2)` and 120 is `var(0,30,3)`. The source/target comparison therefore fails identically for U and T, before any of the 180,315 catalogue-gadget clauses or 600 M assignments can help. This is a semantic negative control, not a claim derived from unequal CNF hashes.

## 5. Reproduction and controls

From this directory:

```bash
python3 obstruction_gate.py --out obstruction_gate.json
```

No solver is called. The program independently reconstructs the near base and its accepted hash, derives all six permutations and both guard orbits, checks every root positive unit and all three exact-one binary alternatives on each of the 57 root edges, and checks the complete corresponding inconsistent core for every moved root class. It also audits the prior guard-0/U formula as described above. `obstruction_gate.json` contains the literal cores and all machine-readable results.

The identity permutation is the positive control and has zero broken root pins. The five nonidentity permutations have respectively 28, 29, 29, 43, and 43 broken root edges (the JSON lists each permutation and its first exact core). Exhausting the four possible colours on each first witness edge gives no assignment satisfying both root requirements. These are deterministic finite checks, not extrapolations from toy SAT experiments.

## 6. Remaining gap and proof boundary

A four-formula cover is not proved. To rescue exactly that list without the invalid colour transfer, one would need a new theorem showing that **every model of the unchanged $B$ itself**, with suitable fresh M assignments, satisfies at least one retained guard/template formula. Alternatively, a concrete near model covered only by omitted guards would refute that particular four-formula list; no such model was constructed. General satisfiability of separately renamed branches does not fill either gap.

Accordingly, this direction stops construction as required. The exact near base could be SAT or UNSAT; no conclusion about that is drawn. The previous bounded UNKNOWN attempts remain UNKNOWN. No long solver, proof-producing solve, full guard-0/U pilot, far sweep, DRAT renaming, or root/tracked-file modification was used.

Even a future validated reduced catalogue cover would only be a prerequisite for possible future proof-producing solves of record `199.62`. **It would not by itself advance parent 1500, the frozen $F_{18}$ cover, any other open record, or a Ramsey bound.**
