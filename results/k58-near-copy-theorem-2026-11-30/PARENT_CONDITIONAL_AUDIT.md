# Audit of the Theorem-C conditional closures of parents 1092 and 1166

## Verdict

**The two new conditional closures are not accepted by this audit.** The advertised
`k58-near-copy.zip`, `near_copy.py`, six guard formulas, and six 45–51 MB DRAT proofs were not
located. Consequently none of the six proof replays, source/target formula identities, or
near-copy maps has been verified. The capped-to-row semantic debt is also still open.

Theorem C itself is no longer an open mathematical prerequisite: the swarm has separately accepted
a self-contained proof and a Lean build of `K58.theoremC` with exactly
`[propext, Classical.choice, Quot.sound]`. Those accepted results discharge Theorem C only; they do
not supply any parent DRAT or capped-to-row bridge and do not alter the verdict here.

The certified ledger remains **65,787 exclusions / 28,741 effective cases / 8,064 open hard
parents**. No row, profile, cover, Lemma-L, or Ramsey-bound conclusion is made.

There is an important bookkeeping distinction:

* **1092 is already certified in the current union by a separate direct row-level proof.** Thus it
  cannot be counted again if the new capped-route claim is later validated.
* **1166 is absent from the current 65,787-case union.** This audit supplies no new proof for it.
  Any later increment must be computed as an explicit set delta, not by blindly adding two.
* The direct case-1634 certificate is separate and remains the source of the current totals.

## 1. Artifact search and exact base identities

`artifact_scan.py` searched filenames under `attachments`, `research`, `results`, `.scratch`, and
`.ultramath`, and examined the central directories of **263 ZIP archives**. There were no unreadable
archives and no filename or ZIP-member match for `near_copy.py` / `k58-near-copy.zip`. Its full
output is in `artifact-scan.log`.

Some old files happen to contain 1092 or 1166 in their names. They do not fill the advertised gap:
the `u*.cnf` examples are 200-variable microbenchmarks; the `case_c*` files are scratch from an
earlier class-1 catalogue-window experiment; pair-local experiments are also unrelated. The old
`p01092.drat.gz` is the separate direct case proof discussed below. A numeric basename match is
not a parent-and-vertex guard identity.

The audit began at commit `cf7e88611850cf505fd93bb8738e6362a9f64b57`. The separate Lean
registration then advanced `HEAD` to `1dcc8875a017e62b8e995e9cab0d551261039864`, changing only
`lean/K58/Check.lean`, `lean/K58/TheoremC.lean`, and `lean/order.txt` in that commit. The formula and
ledger checks were rerun at the latter commit. `audit_scope.py` independently rebuilt the case data
using the independent second-sender enumerator and checked:

| formula | SHA-256 | variables | raw clauses |
|---|---|---:|---:|
| `row.cnf` | `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71` | 17,847 | 169,339 |
| `capped.cnf` | `2b1ebcee0d7b9a6aa152effa71667dc41f6348d2b6d349433135eefe55eb5cc1` | 45,527 | 228,261 |

After normalized clause comparison, every row clause occurs in the capped formula and **58,832**
capped clauses are additional. This shows strengthening, not the implication needed to transfer
UNSAT back to the row. Full identities, unit lists and reference serialization hashes are in
`identity-ledger.json`; those reference hashes are explicitly **not** claimed to identify the missing
producer's formulas.

Both parents have shape 555, four sender guards and 43 colour-1 indicators at vertex 17 (47 units
in total). Their fixed colour-1 neighbourhoods are:

* 1092: $Z_{17}=\{0,1,3,6,7,12,31,35,36,37,38,47,49,50,51,52\}$;
* 1166: $Z_{17}=\{0,1,3,6,7,12,33,35,36,37,38,46,48,49,50,51\}$.

Thus $|Z_{17}|=16$ in both cases.

## 2. What the six guard refutations would prove semantically

For $P\in\{1092,1166\}$ and $x\in\{18,19,20\}$, let $G_{P,x}$ state

$$|N_1(x)\cap Z_{17}|\le 14.$$

A checked refutation of the **original row parent plus $G_{P,x}$** would imply
$|Z_x\cap Z_{17}|\ge15$ in every model of that parent. With the general degree bound
$d_1(x)\le16$, this gives $d_1(x)\in\{15,16\}$. Also $d_1(17)=16$ here. Vertices 17–20 are
pairwise non-colour-1 joined: each is colour-1 joined to the root, so any colour-1 edge between
two of them would close a colour-1 triangle with the root. These are the correct inputs for an
application of Theorem C with $x_0=17$ and $(x_1,x_2,x_3)=(18,19,20)$.

The three refutations for one parent are used together: in any surviving model every $G_{P,x}$
must be false, yielding all three overlaps simultaneously. Theorem C would then contradict the
parent model. This argument requires Theorem C itself, exact guard semantics, and the appropriate
formula proofs; none of the six computations is supplied here.

For an implementation check, since $|Z_{17}|=16$, at-most-14 can be written directly, without an
auxiliary counter, by the sixteen 15-literal clauses

$$\bigvee_{y\in Z_{17}\setminus\{z\}}\neg\operatorname{col}(x,y,1),
\qquad z\in Z_{17}.$$

Each says that one particular 15-subset is not wholly colour-1. A different cardinality encoding
is also possible, but then its guard polarity, fresh-variable allocation, and semantic equivalence
(or model-extension property) must be certified. In particular, bounding all colour-1 neighbours
rather than neighbours inside the displayed $Z_{17}$ would be a different condition.

## 3. The unresolved capped-to-row bridge

Let $R$ be `row.cnf`, $U_P$ the parent units, and $K$ the additional capped layer. A proof of

$$\operatorname{UNSAT}(R\wedge U_P\wedge K\wedge G_{P,x})$$

does **not** follow from $R\subseteq R\wedge K$ to a refutation of $R\wedge U_P$. A sound transfer
needs, for example, a derivation of all cap content from the original theory, or the projection
property

$$\text{every model of }R\wedge U_P\text{ extends to a model of }R\wedge U_P\wedge K$$

(with fresh auxiliary variables existentially projected). Clause inclusion alone gives neither.

This is not merely a theoretical reservation. `K58-row-update-2/UPDATE_2.md` identifies exact root
caps and 378 certified pentagon cuts, but explicitly records **10 colour-pivot clauses and a
291-clause support component as uncertified**, and says that `capped.cnf` contains them. Therefore,
if the advertised proofs use this capped base, even six successful DRAT checks plus Theorem C still
leave the row-level closure unproved until those components are discharged or removed. If a new,
different capped base is intended, its exact generation and extension proof are part of the missing
evidence.

## 4. Evidence status before any closure or total can move

1. **Theorem C — discharged separately:** the accepted mathematical proof is
   `.ultramath/smx3xtkax/m1/theorem-c-proof.md`; the accepted Lean source and build log are
   `.ultramath/smx3xtkax/m3/TheoremC.lean` and `build.log`. Its source SHA-256 is
   `4fcfb5ad853e213e5342c08ad83e46013012fbd6d95bca21706bc0bd247c3e14`, and the log reports only
   the three permitted foundational axioms. This is not parent-closure evidence.
2. **Six concrete computations — still required:** for both $P$ and each $x=18,19,20$, the exact CNF bytes and hash,
   parent-unit identity, $Z_{17}$ identity, at-most-14 encoding (including polarity and all fresh
   variables), raw DRAT bytes and hash, and an independent `drat-trim` run returning `s VERIFIED`
   on that exact target CNF.
3. **Near-copy identity, if used:** `near_copy.py`, its inputs, and the exact source-to-target
   literal/clause map and changed-clause account. A transformed proof must still be checked against
   the final target formula; direct target proofs would make the script unnecessary as trusted
   evidence.
4. **The capped-to-row bridge:** certification of every additional cap component actually present,
   specifically including the unresolved 10-pivot and 291-support debt if this `capped.cnf` is used,
   or clean direct proofs on `row.cnf + the 47 parent units + the guard` instead.
5. **Ledger delta:** recompute membership in the existing union after all checks. The current audit
   has already found 1092 present and 1166 absent; duplicate acceptance is not a new exclusion.

## 5. Separate direct certificates: what was and was not rerun

### Case 1092

`verify_direct1092.py` rebuilt `row.cnf + case 1092's 47 units`, matched the recorded CNF hash

`de50e4f19bc2a5ea5661182b4c7e1f12fd04148750709950a4170c759f1b9b9b`,

and freshly checked the old direct proof (`39,558,774` bytes, SHA-256
`2e00f1061df9ee6619b3f3976675d97a7e3b2ee97f406f17aa1eb9dd7d22aee8`). The checker returned 0,
`s VERIFIED`, 0 RAT lemmas in core, in **8.246 seconds**. See `direct1092-summary.json` and
`direct1092-drat-check.log`. This confirms the **existing direct row-formula ledger entry only**;
it uses neither Theorem C nor a capped formula and does not validate the new conditional route.

### Case 1634

The repository's default `verify.py` was rerun and passed: byte-identical formula reconstruction,
formula/proof/gzip hashes, previous-union size 65,786, absence of 1634, and current arithmetic
65,787 / 28,741 / 8,064. See `direct1634-metadata-check.log`. The **889 MB DRAT was not freshly
replayed** in this audit; the package's retained independent `drat-trim` log remains the full-proof
check. Case 1634 has no evidentiary role in the proposed 1092/1166 guard chain.

## Reproduction

```sh
python3 audit_scope.py > identity-ledger.json
python3 artifact_scan.py > artifact-scan.log
python3 verify_direct1092.py
python3 ../../../results/k58-case1634-row-closure-2026-11-30/verify.py \
  > direct1634-metadata-check.log
```

All scripts other than the repository's own 1634 verifier are local to this audit directory. No
source formula, proof, ledger, or unrelated working tree was modified.
