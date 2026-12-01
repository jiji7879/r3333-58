# Counterexample-guided theorems from the hard1300 arm windows

**Status: CHECKED, explicitly bounded. Eight Ultramath directions were accepted after independent replay. The counterexamples did lead to useful new theorems, most notably an arm-saturation overlap theorem and an order-15 support-transport catalogue. No full parent, cohort, emitter, or wall closure is established. No new DRAT parent certificate is claimed. The accepted global status remains $51\le R_4(3)\le62$.**

## 1. The two errors to avoid when reading the counterexamples

The supplied counterexamples are genuine colouring problems, not artifacts of a malformed CNF. `WU20.cnf` and `WT20.cnf` are host clauses on $B_0\cup B_2$ with only $B_2$ pinned; `W12.cnf` has both $B_1$ and $B_2$ pinned. The wrong-template counterexample was run on `WT20.cnf`, not on the two-template `W12.cnf`. Their canonical one-hot/no-monochromatic-triangle/pin clause multisets were independently regenerated with zero difference.

The U/T difference in the selected clause $C_0=(-354,-368,347,351)$ is local to five vertices. A 16-clause irreducible core on $\{1,31,32,33,36\}$ is DRAT-verified for U. All 16 single-clause deletions have validated SAT models. Replacing exactly the unit for template edge $(32,36)$ from U colour 3 to T colour 1 gives the validated T countermodel. Thus the original counterexample is a template-coordinate fact, not hidden cross-arm geometry.

## 2. Complete arm-star semantics: what is now closed

For one pinned 15-arm $B$ with palette $P$, forbidden colour $k$, and a free pivot arm $X$, consider

$$
C=\neg E(x,a,p)\lor\neg E(x,b,q)\lor E(x,y,k)\lor E(x,z,k).
$$

It is valid **exactly when**

$$t(a,y)=t(a,z)=p,\qquad t(b,y)=t(b,z)=q,\qquad t(y,z)=P\setminus\{p,q\}.$$

The old star-pair lemma proves sufficiency. The new converse uses an explicit whole-window construction: colour the free arm by a transported copy of the template, all cross edges by $k$, and perturb only four pivot edges. If the five template facts fail, the remaining two spoke colours can always be chosen to yield a genuine 30-vertex counter-colouring.

Consequences, all checked exhaustively on both one-pinned-arm windows:

- $737{,}100$ candidates per window; $5{,}400$ valid instances and $731{,}700$ explicitly checked counter-colourings per window;
- every valid instance is a prime implicate: all $21{,}600$ single-literal deletions per window are refuted;
- more generally, $f:B\to\{0,1,2,3\}$ extends to a full window colouring exactly when no two spoke colours reproduce a pinned vertex pair of the same colour. Sufficiency is proved by the same transported-template construction;
- the U and T instance sets each have 5,400 clauses, with intersection 3,360 and symmetric difference 4,080. Every changed clause touches one of the 12 traded template edges.

Scope: this exhausts the specified star-pair shape in **one-pinned-arm windows**. It does not show that an augmented full parent cannot derive such a clause, and it must not be quoted as a global absence claim. Local non-validity does not determine RUP status on a full parent.

## 3. Arm saturation: the strongest new structural theorem

Let the root have profile $(15,15,15,12)$, with the three 15-arms pinned to T or U templates. For a 15-arm $B_c$, suppose **every** $a\in B_c$ has $\deg_c(a)\ge 15$. Then some distinct $a,a'\in B_c$ have at least **five common $c$-neighbours outside $B_c$, and six including the root**.

Write $W$ for the 42 outside slots, $k_w=\#\{a\in B_c:w\in N_c(a)\}$, $T=\sum_wk_w$, and $Q=\sum_w\binom{k_w}{2}$. If every pair has at most four outside common neighbours, then $Q\le4\binom{15}{2}=420$. On the other hand $T\ge210$ and

$$k(k-1)=9k-25+(k-5)^2$$

give $2Q\ge9T-25\cdot42\ge840$, hence $Q\ge420$. Equality forces $k_w=5$ at every slot.

Choose a second pinned 15-arm $B_d$. Each $T_a=N_c(a)\cap B_d$ has size at most five by the five-neighbour cap, while $\sum_a|T_a|=75$, so every $T_a$ is a maximum independent 5-set in colour $c$. The new finite template lemma is:

> In every T/U order-15 template and in every non-arm colour there are exactly 11 independent 5-sets. A distinguished 5-set $H$ meets every one of them in at least two vertices; indeed exactly one such $H$ qualifies in each of the 24 kind/arm/colour cases, and its vertices occur in five pool sets while each other vertex occurs in three.

Consequently,

$$30=15\cdot2\le\sum_a|T_a\cap H|=\sum_{w\in H}k_w=5|H|=25,$$

a contradiction. Independently checked: all 24 template cases; all three physical parent hashes at ranks 1297/1298/1300; all 57 root spokes and all 315 template units per parent. Pure second-moment counting is exactly tight at this point ($420=420$): **template structure, not another convexity estimate, breaks the tie**.

The conclusion is existential and is not itself a physical clause or an emitter certificate. At $m\le14$ the required equality is unavailable. Whether all pairs can have exactly five common outside neighbours is left open.

## 4. Sharper general overlap bounds, with exact scope on sharpness

If $S$ is $c$-independent, every $c$-neighbourhood of a vertex of $S$ misses $S$. Thus pairwise intersections of size at most $k$ imply

$$\sum_{v\in S}\deg_c(v)\le(58-|S|)+k\binom{|S|}{2}.$$

In particular, five degree-15 independent vertices, six degree-14 independent vertices, or five degree-15 plus one degree-8 independent vertex force a pair with three common $c$-neighbours. These are strict improvements to LocalCAT58 and are Lean checked.

Balancing the slot multiplicities $k_w$ gives the stronger second-moment bound using

$$Q_{\min}(T,n)=r\binom{q+1}{2}+(n-r)\binom q2,\qquad (q,r)=\operatorname{divmod}(T,n).$$

Without independence, **nine degree-14 vertices or eleven degree-13 vertices force three common neighbours**. `OverlapSharp.lean`, `Balanced.lean`, and `Certificates.lean` compile with exactly `[propext, Classical.choice, Quot.sound]`.

The associated threshold function $F(n,s,k)=\max\{T:Q_{\min}(T,n)\le k\binom s2\}$ is exact only for the aggregate multiplicity relaxation. It need not be achieved by real set systems: at $(3,10,1)$, $F=18$ while the real pairwise-constrained maximum is 13. Sharpness is therefore claimed only for seven explicitly witnessed cases: $n=58$, $s=5,6,8,9,11$, and $(53,5)$, $(52,6)$. Other rows are upper bounds only.

## 5. The missing order-15 support-transport catalogue

The production support theorem needs a 16-element root arm. A new order-15 version is proved in [`SupportTransport15.lean`](SupportTransport15.lean). Under triangle-freeness, $q\ne r$, $G.col(q,r)=1$, a sender-side `PinnedArm G q 1 n t` with $n\in\{15,16\}$, and a T15 root pinning in the emitted coordinates, the support mask is one of **83 entries**: **72 colour-1 $P_4$ patterns and 11 colour-1 $C_5$ patterns**.

The finite catalogues are exactly

| root template | four-element | five-element | total |
|---|---:|---:|---:|
| T16 | 96 | 16 | 112 |
| U16 | 80 | 16 | 96 |
| T15 | 72 | 11 | 83 |
| U15 | 60 | 11 | 71 |

Order 15 is literal coordinate restriction of order 16, and U is a strict subset of T, so the T catalogue is kind-blind. Every four-subset of a five-entry is listed. All 83 T15 masks and all 71 U15 masks have verified two-block SAT realisations.

There are 18 marked-independent non-path four-sets for T15: 9 C4 and 9 $2K_2$ (30 for U15). These are the additional exclusions beyond the cap and triangle-trivial cases. Independently, at rank 1289 all 57 root spokes and all 105 arm-0 T units are present and the parent SHA-256 matches the manifest.

The independent Lean compilation and [`AxiomCheck15.lean`](AxiomCheck15.lean) give exactly `[propext, Classical.choice, Quot.sound]` for every listed theorem. The sender-side `PinnedArm` premise remains a premise. **No emitter/selector construction, physical guard$/atom agreement, `ChainReady`, native parent proof, or DRAT certificate is supplied.**

## 6. Exact 15-arm versus 16-arm touch boundary

For the arm-vector constraints (each non-arm-colour fibre independent in its template colour graph), the exact totals are:

| template | admissible vectors |
|---|---:|
| U16 | 7,249,945 |
| T16 | 7,253,785 |
| U15 | 3,699,148 |
| T15 | 3,700,504 |

At a **16-arm**, every outside vertex touches the arm in the arm colour. Sixteen masks have exactly one such edge, with fibre sizes $(5,5,5)$. At a **15-arm**, exactly one admissible vector omits the arm colour: a unique resolving partition into three independent 5-sets. Exactly 30 vectors have one arm-colour edge, with fibres $(4,5,5)$. Four explicit 17/18-vertex witness colourings pass `tools/verify_coloring.py`.

This gives the clean rule: **16-arm touch is unconditional; a 15-arm non-touch case should be isolated as the unique extremal partition, with touch handled separately.** It does not yet supply a physical guard.

## 7. Template symmetry and where it helps

Colour-preserving automorphism orders are:

| size | T | U |
|---|---:|---:|
| 12 | 4 | 8 |
| 15 | 2 | 10 |
| 16 | 32 | 160 |

Both order-16 templates are vertex-transitive. Star-pair descriptors have 360 instances at order 15, reducing to 186 T orbits and 42 U orbits; at order 16 there are 480, reducing to 18 and 6. Thus order-15 compression is only about 1.94 or 8.57, while order-16 compression is 26.7 or 80. Cap instances at order 15 give 7,605 and 1,599 orbits.

All subset orbits were independently recomputed, including Burnside checks. All 24 tested `support_embeddings` calls match exact canonical representative sets. GAP/Sage independently confirms the orders and the two order-16 transitivity claims. This favours exploiting symmetry in the 16-arm support tables, not expecting large reductions in the 15-arm banks.

## 8. Aggregate-counting ceiling

With $Q(v)=\sum_c\binom{\deg_c(v)}2$, double counting gives

$$\sum_{u<v}|N_c(u)\cap N_c(v)|=\sum_w\binom{\deg_c(w)}2.$$

The aggregate first codegree moment is therefore only a function of the degree vector. The relaxation using $0\le\deg_c(v)\le16$, $\sum_c\deg_c(v)=n-1$, and $0\le\sum_vQ(v)\le\binom n3$ is integer-feasible for exactly $5\le n\le65$. Hence **global degree aggregates alone cannot prove a bound below 65**. Restricted sender sets supply the extra information; global averaging destroys it.

Writing $n-1=4q+r$, the exact balanced minimum is $Q_{\min}(n)=2q(q-1)+rq$. Its Goodman slack is strictly positive for every $n\ge5$; checked algebraically and independently for every $5\le n\le400$. The exact profile counts include 11 at $n=58$. The hard1300 cohort is exactly 1,280 rows of $(15,15,15,12)$ and 20 of $(16,15,15,11)$. This is a barrier for that narrow constraint family, not for CAT58/R2, templates, SAT, or classification.

## 9. Corrections and claims deliberately not accepted

- The first arm-vector DP did not keep fibres disjoint and over-counted 60,698,457 and 31,855,013. The accepted totals are in §6 after fixing and independently replaying the convolution.
- The balanced threshold $F$ was initially called exact for all real set systems. Its scope was corrected to the aggregate relaxation and seven explicit witnesses.
- The first aggregate note had a wrong Goodman algebra/equality statement. It is replaced by the exact formula in §8.
- A proposed universal non-RUP fixpoint for the unpinned six-cap omitted forced literals $\neg E(s,s',c)$ for every pair in the six-set. That direction was rejected twice and **the whole-family non-RUP statement is not accepted here**. The elementary template-free five-neighbour cap itself remains valid.
- General clauses about “sharpness” mean sharpness of the stated relaxation or template model, never of a $K_{58}$ colouring. Local SAT is never treated as full-parent SAT, and a solver timeout or UP silence is not evidence of unsatisfiability.

## 10. Actual obligations for the next parent-level step

1. Consume arm saturation through a sound selector/witness encoding, including the guard-to-count and atom-order obligations.
2. Discharge the sender-side `PinnedArm` and physical premises when using the 83-entry catalogue; do not infer them from the root units alone.
3. Build the emitter/`ChainReady` bridge before claiming that the catalogue has propagation content at a hard parent.
4. Test the 18 new four-set exclusions natively at explicit physical senders. They are structural consequences of classification, not DRAT-free additions to a parent.
5. Use the unique 15-arm non-touch partition and the arm-saturation equality cases as finite case splits, rather than mining more two-negative/two-positive star-pair clauses in the already exhausted local shape.

## Verification map

The coordinator's independent checks included: full semantic replay of 1,474,200 star candidates; 1,463,400 window counter-colourings and 43,200 deletion models; DRAT replay of the five-vertex core; all 24 arm/template finite-lemma cases; exact hashes and positive units at ranks 1289/1297/1298/1300; all 154 catalogue realisations; independent DP and C++ arm-vector convolutions; independent GAP/Sage group checks; and fresh Lean builds with axiom queries.

A compact template checker is in [`checks/finite_template_check.py`](checks/finite_template_check.py), with its receipt in [`checks/finite_template_check.json`](checks/finite_template_check.json). The kernel-checked source is [`SupportTransport15.lean`](SupportTransport15.lean). Larger query and proof files remain uncommitted at their existing `.ultramath/smx4s1hsi/` paths; they are not production parent certificates. The source reports are in member directories of the completed run `smx4s1hsi`.
