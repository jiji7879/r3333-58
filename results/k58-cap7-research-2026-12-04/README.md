# Cap-seven: verified lemmas and remaining gaps

## Status

**Cap-7 is not refuted. General C7d and the common-site union-28 case remain open.**
The claimed separate union-28 proof has now been checked and is withdrawn due
to an off-by-one count; the exact correction is in
[`work/equality28/RETRACTION.md`](work/equality28/RETRACTION.md). The pointwise
`60+a_c(y)=70` claim is also withdrawn, as detailed below. These corrections
do not affect the per-colour codegree sum 2030.

The earlier retraction of the broader no-common-site claim is in
[../k58-cap7-progress-2026-12-04/RETRACTION.md](../k58-cap7-progress-2026-12-04/RETRACTION.md).
There can be at most one common exterior site, but a singleton common site is
allowed (red $K_{4,3}$). The unrelated four-colour cell counts remain valid.

## Accepted structural results

## Finite K15 balance theorem and exact per-colour mass

Every good three-colouring of $K_{15}$ has deficiency profile $(5,5,5)$,
hence 35 edges in each colour. The proof is a normalized finite computation,
not a completeness claim about isomorphism classes. Root normalization leaves
91 graph edge variables. One case handles colour-0 deficiency one, and all 91
ordered pairs cover colour-0 deficiency three. Independently regenerated CNFs
for every case are UNSAT and **all 92 DRAT proofs were replayed to `s VERIFIED`**
with the trusted checker. The balanced U15 control is SAT. Case coverage was
re-checked using the complete list of pairs.

This proves the per-colour codegree sum
$$58\cdot35=2030$$
with mean exactly 5 and total cap-deficit 812. There is no need to assume
the two-template classification for this statement. It does not prove cap-7.

**Correction.** The pointwise local identity remains
$$\sum_{z\in N_c(y)}q(y,z)=60+a_c(y),\qquad a_0(y)+a_1(y)+a_2(y)=30.$$
Here $a_c(y)$ counts the red links $R(x)$ containing $y$ in which $y$ has
colour-$c$ degree 5. Each link has 10 such vertices, but these vertices can
vary from link to link, so the finite theorem gives only
$\sum_y a_c(y)=58\cdot10$ for fixed $c$, hence average $a_c(y)=10$ and the
global sum 2030 above. It does **not** give $a_c(y)=10$ or
$60+a_c(y)=70$ at each $y$. The stronger statement printed in an earlier
version of this README is retracted; only its averaged consequence is valid.

The self-contained verification code is in `work/k0/replay_k0.py`. It
regenerates each exact formula, checks a balanced positive control, hashes the
CNFs and DRATs, and requires proof-checker success for every case. Its default
encoder is `work/k0/k0_cert.py` in this package. `checks/coverage.json` and
`checks/replay.log` record the case coverage and trusted-checker outcomes.
The raw proofs (~4.14GB) remain under `.scratch/k58-cap7-k0-proof/`, outside
Git, not as an unvalidated archive claim. `work/k0/README.md` has replay
instructions and scope; `checks/templates.log` confirms the corrected 0/36/48
U15/T15/T16 trade tables. Conditional wording in the intermediate notes is
superseded by this completed certificate.

## Equality-28 claim withdrawn after proof-file audit

The proposed hand proof has an off-by-one error. Its set $M$ of vertices red
to none of $U,V,X$ excludes $X$ and has cardinality $17+s$, not $16+s$.
The draft and its original checker both used $16+s$, effectively removing $X$
twice, and derived $a_0=g-1$. The correct identity is
$$a_0=g.$$
Indeed, the sites in $P\setminus R(X)$ meeting no chart are exactly the
$M$-vertices meeting no selected mark. Thus $g\ge0$ gives no contradiction.
Only the earlier weak bounds
$$|\cup A_i|\le28,\qquad q(U,X)+q(V,X)\ge11$$
survive. The 27-site bound, the union-28 exclusion and the codegree-12 bound
are withdrawn. Corrected arithmetic finds 21 systems in the exploratory box
and five union-28 systems satisfying every one of the six incidence equations;
this kills the attempted arithmetic contradiction, not the full graphs (which
are not constructed). See `work/equality28/RETRACTION.md`,
`work/equality28/check_counts.py`, and `checks/correction-counts.log`.
The old `counts.log` and `package-equality28.log` are retained only as records
of the failed shared-assumption check. The smaller 42-vertex model in
`scope.md` remains an auxiliary relaxation, not a full 58-vertex conclusion.


### Site identities and common-site constraints

For a seven-pair $(u,v)$ and a site $x\in P$, put $S=R(x)\cap H$, $h=|S|$.
Let $N$ be vertices red to none of $u,v,x$ and $a_y=|R(y)\cap S|$. Then
$$\sum_{y\in N}a_y=12h,\qquad
\sum_{y\in N}\binom{a_y}{2}=\sum_{\{s,s'\}\subseteq S}(q(s,s')-3),$$
$$|N|=17+q(u,x)+q(v,x)-h.$$
Cap-7 plus convexity gives $h\le4$. At $h=4$,
let $\alpha=q(u,x)-4$, $\beta=q(v,x)-4$ and $D=\sum_{\{s,s'\}\subseteq S}(7-q)$.
Then
$$D+3\le\alpha+\beta\le6,$$
so common-site marks have pairwise codegree deficit at most 3, and the sum of
the two centre codegrees is at least 11. For the C4 diamond this gives
$$q(c,d)+q(u,x)+q(v,x)\ge18.$$
This constrains common-site layouts; it does not eliminate them.
At $h=3$ the corrected conclusion is $q(u,x)+q(v,x)\ge10$, not both being 7.
At least 13 of the 33 exterior sites have $|R(x)\cap H|\ge3$.
See `work/site/site_lemma.md`; `checks/site.log` reproduces all integer tables
and 21,924 + 25,230 + 106 explicit-graph identity checks.

### Exterior transfer

For an overlap-$t$ pair, with $Q$ the cap,
$$B(26+t,13t)\le\sum_p\binom{s_p}{2}
=\sum_{h<h'}(q(h,h')-2)\le(Q-2)\binom t2.$$
It proves $q_{\max}\ge7$ and handles the tight $Q=6$ regime explicitly.
For each seven-pair, an exterior site has at most four red neighbours among
its seven marks, and $\sum_{h<h'}q(h,h')\ge125$.
Using $\alpha\le16$, mutually-seven mark triples have 1–2 common exterior
sites. This is not an $\alpha\ge17$ proof. See `work/transfer/`.
Its feasible aggregate histogram is explicitly retained in
`checks/feasible-histogram.json`; the auxiliary LP script's SciPy API failure
was handled by direct arithmetic, not treated as evidence either way.

### Corrected spectral cap inequality

Let $A$ be a triangle-free $d$-regular adjacency matrix and $C=A^2-dI$.
If all nonedge codegrees are at most $c$, then $C'=c(J-I-A)-C$ is nonnegative
with row sum $R=c(n-d-1)-d(d-1)$, and for $\lambda\ne d$:
$$|\lambda^2+c\lambda+c-d|\le R.$$
The proof uses Perron's nonnegative-row-sum bound, not an erroneous
entrywise-to-spectral implication. Cap 7 yields $\lambda_2\le6.710$ and
$\lambda_{\min}\ge-13.710$ to 3 decimals. This is a candidate filter, not a
refutation. `checks/spectral.log` verifies it on all 5,042 cyclic graphs and on
the $\alpha=16$ graph. Low-order traces/moments are feasible; that does not
exclude higher-order methods.

### Exact finite exclusions and template countermodels

Native independent replays found no cap-7 Cayley graph of either order-58 group.
They reproduced 5,042 circulants and Dihedral triangle-free counts
$0,0,51156,313432,192038,45066,14210,77558760$, all with zero cap-7 survivors.
Cyclic max-codegree counts at $8,\ldots,14$ are
$(2,196,2100,1610,966,140,28)$. These exclude only Cayley red graphs.

All 982 forbidden chart triples have placements satisfying the stated
label/codegree layer. Hence the pure-T-impossible conjecture is false: 7,454 of
8,436 pure-T triples are possible. U charts have zero trades (monochromatic
4-cycles with differently coloured diagonals); every T chart has 36.
`checks/stats.log` distinguishes the full intersection set ($|P|$) from the
actual class-bound subset ($|P^+|$): the latter has min 152, max 34,672 and
mean 5296.965. The nesting superset's max is 38,304; these counts are not
interchangeable. `fastcheck.py` passed all 982 countermodels and the full
`trace.py` output passed independent replay.

### Trade-diagonal audit cross-check

An independent enumerator uses the **complement of each actual cycle's edges**
for its two diagonals, rather than hard-coding the same diagonal pair for all
three cyclic orders. It returns 0 U16 trades and 0 U15 trades, versus 48 T16
trades and 36 T15 trades. The alternative $(14,20)$ computation produced an
incorrect diagonal assignment, not a counterexample to the kit invariant. See
`work/template/countercheck.py` and `checks/package-countercheck.log`.

## What remains open

* There is no general solution of cap-7 or proof that $\alpha(G)\ge17$.
* Singleton common sites can exist; common-site cases need the actual colour
  or template constraints, not a misapplied $K_{4,4}$ exclusion. The diamond
  common-site union can still have size 28; no new bound has replaced it.
* Pure-T mutual-seven triples still occur; codegree/label counting alone is
  insufficient for C8.
* Non-Cayley red graphs, all remaining chart families, other parents and the
  unreturned-ticket side are not resolved by these results.

## Reproduction

Run from the project root (the named working directory for template/census data):

```sh
python3 results/k58-cap7-research-2026-12-04/work/equality28/check_counts.py
python3 results/k58-cap7-research-2026-12-04/work/site/verify_site_lemma.py
python3 results/k58-cap7-research-2026-12-04/work/transfer/verify.py

cd results/k58-cap7-research-2026-12-04/work/template/code
python3 fastcheck.py
python3 verify.py
python3 stats.py

cd ../../cayley
cc -std=c99 -O2 circ58_census.c -o circ58_census && ./circ58_census
cc -std=c99 -O2 dihedral29b.c -o dihedral29b
for k in 1 3 5 7 9 11 13 15; do ./dihedral29b $k; done

cd ../spectral
python3 spectral_check.py
```

The full Cayley replay takes several minutes. All raw logs are included in
`checks/`. Python's standard library suffices for the site and template
checks; numpy/HiGHS are needed only for spectral/moment checks. No large
solver is required for the lemmas themselves.
