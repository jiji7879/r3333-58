# Coordinator review of `smx4dwl25`

**Status: four bounded directions accepted. Two useful structural results are established: (1) the 267/302 star-cascade residue is decoded by an elementary arm-local star-pair lemma, with two named exceptions; (2) CAT58 is localised to prescribed vertex sets, and a new arm-local second-moment argument gives genuinely stronger overlap thresholds. The first is native-certificate-backed but does not add propagation power; the second is a counting theorem, not a hard-parent refutation or a guard/emitter bridge. No new full-parent solve, cohort closure, wall result, or bound change is claimed. The accepted global status remains $51 \le R_4(3) \le 62$.**

## 1. Exact scope and reviewed sources

The inputs are the frozen, historically certified **slow full-root hard1300** parents, not ordinary wall rows. This run did not redo the completed rank1297/rank1300 whole-parent refutations or the earlier archive/core review. It regenerated and **bounded to the manifest** the following structural-test parents:

| rank | case identity | kinds | parent SHA-256 |
|---|---|---|---|
| 1298 | `ba5425f0a319b01fc7c8b1a0dbbe50b349b4d5d36210f8b19207ce3962f347d4` | `TTU-`, charge 9 | `7af7ba5d5a329fb232bc3b00cd56327728c6a9f71f0c4ff2196d1c68cd8e628d` |
| 1289 | `8183f3c814ee7540a371d24f3e8c95bbbb612c27242f027e3e53ced3237eebed` | `TTT-`, charge 11 | `669910a518534c1504ac42dfb8328acf1814156142615fda975847c822fb51d9` |

Neither is a fresh full-parent closure in this run. `1297` was also used read-only for transfer replay.

Members: m1/d1 (cascade decode), m2/d3 (countermodel-first check), m3/d2 (overlap), m4/d4 (support transport). All four were accepted after coordinator checks. m3 was rejected once, then corrected the Lean syntax and retracted the overbroad clause-impossibility statement. The accepted, member-authored inputs are `.ultramath/smx4dwl25/m1/report.md`, `.ultramath/smx4dwl25/m2/report.md`, `.ultramath/smx4dwl25/m3/report.md`, and `.ultramath/smx4dwl25/m4/report.md`. Coordinator checks below, rather than every reported sweep count, determine the accepted scope.

## 2. Star-pair / two-pin collision: the residue is decoded

Let $B$ carry a pinned three-colouring $t$ with palette $P$, with no monochromatic triangle. Let $k\notin P$, let $x\notin B$, and write $f(y)$ for the colour of $xy$. Let $y,z,a,b\in B$ be distinct, $p,q\in P$ distinct, and $r=P\setminus\{p,q\}$. If

$$t(a,y)=t(a,z)=p,\qquad t(b,y)=t(b,z)=q,\qquad t(y,z)=r,$$

then every such four-colouring on $B\cup\{x\}$ satisfies

$$\neg E(x,a,p)\lor\neg E(x,b,q)\lor E(x,y,k)\lor E(x,z,k).$$

**Proof.** If both negative literals are false and the two $k$-spokes are also false, then $f(y)$ cannot be $p$ or $q$ (monochromatic triangles using $a$ or $b$), and cannot be $k$, so it is $r$. The same holds for $f(z)$. Together with $t(y,z)=r$ this makes $\{x,y,z\}$ a monochromatic triangle. This uses only the fixed template edges and ordinary at-least-one-colour constraints.

**Independent inventory check.** From the actual physical edge numbering and frozen template data, the coordinator re-decoded all $267+302=569$ retained residue clauses and obtained **567 instances**, split **266 on rank1297 and 301 on rank1300**. There are exactly two exceptions:

* rank1297: `(-4176 -4165 4146 4147)`, with repeated positive literals on one edge: the separate two-pinned-triangle/palette argument described by m1;
* rank1300: `(-5145 -5108 -3711 5131)`, with three distinct star centres: the separate cross-arm strengthening described by m1, not an instance of the above lemma.

The independent role generator gives $720$ role combinations per pinned arm and **92,880 role occurrences** for each `TTT-` or `TTU-` three-template prefix. After collapsing clauses as literal sets, these are **46,440 distinct clauses** per kinds tuple. The factor two comes from the remaining-colour/positive-endpoint symmetry. Thus `92,880` must not be reported as a distinct clause count or as new distinct mined core entries. The accepted theorem is the explicit pinned-template schema above; it is **arm-local**, not cross-arm geometry.

### Native exact-parent certificates

Both selected instances were independently role-checked and replayed against the exact rank1298 TTU- parent, whose auxiliary extension is retained. The query body is the parent followed by the negated-literal false cube, not by the proved clause as an assumption.

| member/clause | physical role | query SHA-256 | proof SHA-256 | result |
|---|---|---|---|---|
| m1/C1 `(-345 -350 387 395)` | block 2, kind U, pivot 1 | `0d334a7e2591f3b206458041c5bfd6d42e00e7c242d2d67bca6cb11f55d370f6` | `a58716dc6528da52cbdcec98550e35f74bd9ee3416bacaf90a05ee6bca95ee3f` | `s VERIFIED`, exit 0, 0 warnings |
| m1/C2 `(-285 -292 318 334)` | block 1, kind T, pivot 1 | `e319ba3064061b124096aee44f049b8125b932b1d66e5d3b35c0e9e760150635` | `5a52d241d0ed071b277cb829f8c1f4dabd6797e931b845bed9ffdff376e35138` | `s VERIFIED`, exit 0, 0 warnings |
| m2/U instance `(-354 -368 347 351)` | block 2 U, pivot 1 | `5e045d287caab5227b4dc4f4db19e894fbf3148f88fe74ccb123c00b724e521e` | `43bdeb7b31e3452131c940c4f9b532a5660a991066de1dfa9945e6bdbfffeddf` | `s VERIFIED`, exit 0, 0 warnings |

The m2 report's prose names an older proof hash `36f984e6…`; it does not match the current `cert_main.json` or proof. The accepted hash is **`43bdeb7b…` above**, whose regenerated bytes were checked by native `drat-trim`.

### Refutation-first local models

The coordinator re-ran CaDiCaL on the small arm windows and checked every returned satisfying assignment against all clauses rather than trusting `s SATISFIABLE` alone.

| local input | verdict | independent scope |
|---|---|---|
| U-template two-block window `WU20.cnf` | SAT | all 19,390 clauses satisfied by returned model; 1,740 relevant variables covered |
| T-template two-block window `W12.cnf` | SAT | all 19,495 clauses satisfied by returned model |
| U window + negation of `(-354 -368 347 351)` | UNSAT | exact selected star-pair false cube |
| T window + negation of the same U-specific clause | SAT | all 19,394 clauses satisfied: a real wrong-template counterexample |
| U window + negation of the strengthened width-3 subclause | SAT | all 19,393 clauses satisfied: that strengthening is not locally forced |

These models show non-vacuity of the separate small windows and distinguish U/T template content. They are **not** models of a full root parent, and local SAT/UP failure never implies parent SAT. The broad additional catalogue counts and `604,800`-cross-family claims were not all independently re-run and are not needed for the accepted decode.

## 3. Localised CAT58 (R1), Lean checked

For an arbitrary finite vertex type of cardinality $58$ and a four-colouring $G$, `K58.exists_pair_large_inter_of_sum` proves

$$\sum_{v\in S}\deg_c(v)>58+k\binom{|S|}{2}
\quad\Longrightarrow\quad
\exists u\in S\,\exists v\in S\,\left(u\ne v\land |N_c(u)\cap N_c(v)|\ge k+1\right).$$

The underlying proof is a finite induction for unequal neighbourhood sizes: each new neighbourhood has no more than $k|S'|$ overlap with the earlier union, hence sum of sizes is at most the union size plus $k\binom{|S|}{2}$. The union is bounded by $58$. This decomposition needs no global critical vertex set.

The exported corollaries are:

* six vertices of $c$-degree at least 15: $90>58+2\binom62=88$;
* five vertices of $c$-degree at least 16: $80>58+2\binom52=78$;
* five of degrees at least 15 and one further distinct vertex of degree at least 14: $89>88$.

The coordinator compiled the repaired original file, independently emitted a new `.olean`, and queried all five results. `K58.sum_card_le_biUnion_add`, `K58.exists_pair_large_inter_of_sum`, `K58.local_six`, `K58.local_five`, and `K58.local_six_mixed` each depend only on `[propext, Classical.choice, Quot.sound]`. No `sorryAx` or `native_decide` appears. See [the Lean source](checks/LocalCAT58.lean) and [axiom/type output](logs/axiom-final.log). This is a counting existential for a chosen $S$, not an assertion about two arbitrary degree-16 vertices, a compact cover, or guard factors.

## 4. Arm-local second moment (R2), hand proof and exact computation

Let $B=B_c$ be the root's colour-$c$ arm in profile $(15,15,15,12)$ and choose **distinct** senders $a_1,\dots,a_m\in B$ with $\deg_c(a_i)\ge15$. No internal edge of $B$ has colour $c$, since it would close a root triangle. Thus a sender's only possible colour-$c$ neighbour in $B\cup\{0\}$ is the root. Each sender has at least $14$ colour-$c$ neighbours in the $n=57-|B|$ slots outside $B\cup\{0\}$.

Write $k_w=\#\{i:w\in N_c(a_i)\}$, $T=\sum_w k_w$, and

$$Q=\sum_w\binom{k_w}{2}=\sum_{i<j}|N_c(a_i)\cap N_c(a_j)\setminus B|.$$

Then $T\ge14m$. For fixed $T$, the integer minimum is attained when the $k_w$ differ by at most one: if two counts differ by at least two, moving an incidence from the larger to the smaller strictly decreases $\sum\binom{k_w}{2}$. With $q,r$ the quotient and remainder of $T/n$,

$$Q\ge r\binom{q+1}{2}+(n-r)\binom q2.$$

If every sender pair meets in at most $t-1$ outside vertices, $Q\le(t-1)\binom m2$; violating this bound forces a pair with $t$ outside common neighbours. The independent exact computations give:

| $|B|$ | $n$ | $m$ | $T=14m$ | exact $Q_{\min}$ | $(t-1)\binom m2$ | outside | plus root |
|---|---:|---:|---:|---:|---:|---:|---:|
| 15 | 42 | 4 | 56 | 14 | 12 | 3 | 4 |
| 15 | 42 | 7 | 98 | 70 | 63 | 4 | 5 |
| 15 | 42 | 16 | 224 | 490 | 480 | 5 | 6 |
| 12 | 45 | 5 | 70 | 25 | 20 | 3 | 4 |
| 12 | 45 | 8 | 112 | 89 | 84 | 4 | 5 |

The $m=16$ row is pure arithmetic needed to check the submitted table; it is **vacuous as an instantiation with 16 distinct vertices in a 15-arm**. The substantive new usable shape is especially **four degree-15 senders giving three shared outside neighbours, hence four including the root**, compared with CAT58's six-sender, three-total-neighbour formulation.

The coordinator's independent dynamic programme checked all five actual slot/sum optima; exhaustive checks agreed with the balanced minimum on 19,530 small count vectors and with double counting on 5,050 small set systems. It also checked the balancing construction and the exact reported sharpness values $(n,m)=(42,3)\Rightarrow Q_{\min}=0$ and $(45,4)\Rightarrow Q_{\min}=11$. See [input-independent source](checks/check_second_moment.py) and [receipt](checks/second-moment.json). The member's corrected auxiliary DP checks eight smaller $(T,n)$ pairs; it does not include $T=224$, so the coordinator explicitly recomputed that row. R2 is a hand proof supported by these computations, **not a Lean theorem**.

## 5. Existing cap and third-parent transfer

m3 also checked `-3225 -3385 -3541 -3693 -3841 -3985`: vertex 31 cannot have six colour-0 neighbours among vertices 16–21 of the T-pinned arm 1. This is the **existing five-neighbour cap**, not R2 packaged as a clause. It has useful cross-kind transfer evidence, not a new overlap certificate.

| destination | query SHA-256 | proof SHA-256 / size | result |
|---|---|---|---|
| rank1298, 29,782 vars | `d3f24565bb21e62489208c4b45de8404a186716bb5f4e2cae521e661441546e3` | `740123d5a00360f166ee1d993a2cd1fe0a388d7ae76da6a5352d841a98dae5d9`, 6,841 B | 919 propagation additions + empty clause, `s VERIFIED`, 0 warnings |
| rank1297, 29,942 vars | `5d5fa6489d97b9fc27dfd47852c4760a7b8df55b49ddda8024705e8924d3cbe0` | `905d6b561f4195a836c7bdaac22429f7ac35a3fe4ee4ab6d4d9a74c9793d1e9a`, 6,841 B | same transfer, `s VERIFIED`, 0 warnings |

m3 checked rank1298 prefix membership and m4 checked rank1289, without claiming a new lemma. For rank1289, the coordinator independently found: 134,995 exact physical host prefix clauses, all 57 root spokes, all 315 T-template units, and 503 parent units. It then replayed the known clause `(-5158 -5152 5123 5139)`: query SHA `111190f6bcee539beab5a8530b5f029232d30ccece6ef22096395737c603ba15`, proof SHA `69fc1884ed810bca5a844bc00c7eab32841f3bd7219d21dcbc8dcd2734d27bac`, native `s VERIFIED`, 0 warnings. Both altered-colour and dropped-literal controls returned `s NOT VERIFIED`, 0 warnings. The queries' parent bodies and negated clause suffixes were parsed and matched, and both controls were checked by coordinator replay (which returned exit 1 as expected).

## 6. Support/emitter boundary

The current `K58.SupportTransport` mask theorem requires a **root T16 pinning/equivalence**, whereas the selected hard1300 root has arms $15,15,15,12$. Its direct mask-transport instance therefore does not apply at this designated root. Exact values are `PinnedArm G r 0 16 true` in the `support_mask_mem` prerequisites and root-coordinate equivalence `↥(arm G r 0) ≃ Fin 16`.

The accepted conclusion is **only** that the existing 16-arm catalogue cannot be instantiated cold at this root. It does not prove that a future 15-arm catalogue, a different rooted sender, or selector/witness encoding is impossible. In particular, bare `.ready` vacuity is not counted as physical support content. The following obligations remain open:

* emitted physical guards $\Rightarrow$ exact finite count;
* emitted order/atom agreement with the template coordinates;
* completeness/classification and sequential `ChainReady` conditions;
* turning the new four-sender overlap into a non-vacuous physical selector certificate on an exact hard parent.

## 7. Review corrections and what is still open

* The original m3 Lean source had a standalone unsupported `omit [Fintype V] in`. Deleting only that line was the coordinator's initial successful repair. The accepted source now removes it and disables the corresponding linter before the namespace; the actual submitted repaired file was freshly compiled and axiom checked.
* m3 initially said a clause certificate for R2 was "impossible in principle". That was correctly rejected. The corrected report claims only that one chosen fixed-literal candidate is not direct physical RUP. Existential overlap can be expressed using an explicit auxiliary selector/witness encoding; that encoding and its soundness obligations are still untested. The actual selected experiment uses **five senders × three outside vertices, i.e. 15 negative literals**, not width 10.
* A coordinator reconstruction—not the member's final script—initially wrote the rank1298 header size 29,782 onto a rank1297 query. Native checking correctly rejected that malformed reconstruction. Rebuilding with the correct 29,942-variable header gives the valid transfer in §5; the failed coordinator query is not a counterexample or evidence about either parent.
* m1's 267/302 intermediate `stars.json` is its filtered 266/301 instance inventory. The full checked input was reconstructed from the retained `casc1297.json` and `casc1300.json`, not guessed from a filename or byte count.
* m2's old proof hash `36f984e6…` is not used here. Its current, validated proof hash is `43bdeb7b…` as listed above.
* Neither local windows nor a proof over an UNSAT parent establishes non-vacuity of a **whole parent**. Both accepted arm lemmas are structural theorems under explicit pinned-template/root-degree hypotheses, not new row closures or claims of faster search.
* The `5+5+5` partition counts, broad clause-space sweeps, all-family RUP scans, and full-prefix UP-redundancy checks reported by members were not independently repeated. They are not the basis of any accepted global or absence conclusion.

## 8. Receipts and reproduction

Compact checked artifacts are in [checks/](checks/) and [logs/](logs/):

* `replay.py`, `native.json`, and native logs: independent exact query generation and `drat-trim` calls for the selected parent proofs and negative controls;
* `check_residue.py`, `structure.json`, and `structure.log`: independent 567-instance/two-exception inventory and physical role/parent/query validation;
* `check_windows.py`, `windows.json`, and native SAT logs: local CaDiCaL solves plus full per-clause model validation;
* `check_second_moment.py`, `second-moment.json`, and its log: exact overlap arithmetic;
* `LocalCAT58.lean`, `axiom_check.lean`, and `axiom-final.log`: fresh compilation and pure-kernel axiom status of R1.

The checking scripts write large regenerated queries into `.scratch/hard1300-mining-review/smx4dwl25/`; those files are deliberately not committed. The `.ultramath/` source artifacts and scratch queries are retained in the VM at their existing paths. No production parent, frozen encoder, solver option, or campaign ledger was modified.

The final Ultramath board ended **solved** with four accepted bounded solutions. That means this mining subtask has checked answers, not that the K58 upper-bound campaign or the Ramsey bound has moved.
