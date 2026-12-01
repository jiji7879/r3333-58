# Case 1500: a certified full-D2 placement-branch exclusion

## Result and scope

**The positive 50-literal placement branch of hard second-sender case 1500
(row `00457a253b04`) is excluded by a fresh UNSAT DRAT certificate,
independently replayed against the exact full-D2 formula.** This is new
certified progress on an exact unresolved branch object.

It is **not yet a full case-1500 exclusion**. The original hard parent has an
exact residual, the complementary negated-placement branch with the same D
extension. Therefore the parent counts and frozen cover remain unchanged
unless that residual is independently refuted:

* second sender: 65,790 exclusions / 28,738 effective cases / 8,061 open hard
  parents;
* frozen cover: 101,594 CERTIFIED / 11,585 OPEN.

The unrestricted full-D2 parent formula returned UNKNOWN at 600 seconds. No
partial proof from that run was retained or used.

## Mathematical strengthening

At centre 17 and partners 18,19, Lemma D gives the exact condition

```
3 <= | (Z18 \ Z17) union (Z19 \ Z17) |.
```

This is the contrapositive of `K58.no_two_near_copy`, applied using the checked
root units and triangle clauses showing that 17,18,19 are pairwise non-colour-1
joined. Unlike the overlap-14 split, this encodes the entire outside-union
consequence and uses only one query. `D2Outside.lean` proves the same statement
as `K58.three_outside_of_pairwise`; `lean-check.log` reports only
`[propext, Classical.choice, Quot.sound]`.

The exact parent is plain `row.cnf + 47 units`, SHA-256
`56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e`.
The fixed `Z17`, all 43 indicators, four senders and three non-colour-1 central
edges are checked by `build_d_union.py`. No caps, lex leaders, orbit placement,
profile-name assumption or capped-to-row inclusion is used.

### Extension semantics

There are 39 candidate vertices outside `Z17 union {17,18,19}`. Central vertices
cannot occur in either difference because of self-exclusion and the pairwise
non-colour-1 edges. Fresh variables `q_v` are exactly defined by
`q_v <-> col(18,v,1) or col(19,v,1)`, using three clauses per vertex. All eight
truth patterns are checked for each candidate.

A generalized Sinz counter enforces at most 36 true **negated** `q_v`, exactly
at least three true `q_v`. The state invariant, soundness and canonical
existential extension are proved in `SEMANTICS.md`. The implementation is also
exhaustively checked for `n<=6`, every `k<=min(n,3)`, over both input and state
assignments. `independent_check.py` reparses the actual emitted formula with a
second case enumerator, checks its exact OR prefix and fresh variable ranges,
and passes positive/negative controls on the actual counter bytes.

Thus every model of the physical parent extends to the full-D2 formula. UNSAT
of that formula therefore implies UNSAT of the physical parent. This is the
semantic step that distinguishes a valid strengthening from an unsupported
query assumption.

## Certified positive branch

The old positive base is `row + 47 case units + 50 placement units`, rebuilt
with the exact SHA-256
`d3a930594cde4d4bb0d37eac75a7fc8508b15f99867d07f1b19e412be903c03f`.
The placement was independently checked on all 120 edges and all 560 triangles
of `N_1(17)`. The negative base instead adds one 50-literal clause containing
the negation of every positive placement literal; its exact base SHA-256 is
`cc30268cf02f9098e1a5ee80688a681868df1ae932ed8a21334689e6edccc37e`.
The two branches are exhaustive and mutually exclusive, without catalogue
completeness or a one-orbit placement assumption.

`build_branches.py` appends the identical 2,820-clause D layer to each base,
without auxiliary renumbering. The positive strengthened formula is:

| field | value |
|---|---|
| path | `out/case1500-pos-D2-union-ge3.cnf` |
| SHA-256 | `4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441` |
| variables | 19,254 |
| clauses | 172,256 = 169,436 positive base + 2,820 D clauses |
| solver | retained Kissat, hash `b77de62f…097f` |
| flags | `-q --unsat --factor=false --time=600` |
| verdict | `s UNSATISFIABLE`, return code 20 |
| wall time | 504 seconds |
| raw DRAT | 845,474,009 bytes |
| raw DRAT SHA-256 | `445500bdbc903ee19f42549655576561486ebd9b3c0c049fb070adea219b61b6` |

The complete run receipt is
`logs/case1500-pos-D2-union-ge3.run.receipt`.

### Independent replay

`drat-trim` (SHA-256 `dad6a5ff…d454`) checked the raw DRAT against the exact CNF
above and returned:

```
c 7302 of 172256 clauses in core
c 3245821 of 10022721 lemmas in core using 157127015 resolution steps
c 0 RAT lemmas in core; 1868504 redundant literals in core lemmas
s VERIFIED
c verification time: 451.750 seconds
checker_returncode=0
```

The full output and input/proof identities are in
`logs/case1500-pos-D2-union-ge3.drat-trim.log`. The checker output uses a
carriage return before `s VERIFIED`; an initial wrapper anchor therefore emitted
a false parser failure *after* successful verification. The anchor is fixed,
and the quoted checker log itself is unambiguous.

The compressed proof is
`proofs/case1500-pos-D2-union-ge3.drat.gz`, 518,834,202 bytes, SHA-256
`5562cabde23f14706ee79469f8a7c17dec27815d931b43024ddbc1f5b131999d`.
Its decompression was checked to recover the raw byte count and hash above;
see `proofs/case1500-pos-D2-union-ge3.identity.json`.

## Exact residual, not a false parent closure

The complementary strengthened negative formula is
`out/case1500-neg-D2-union-ge3.cnf`, SHA-256
`222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9`,
with 19,254 variables and 172,207 clauses.

Because the positive branch is now UNSAT, every model of the original case
parent must satisfy the 50-literal negative clause. Every such model also
extends to the D layer. Conversely, the negative+D formula includes the
original parent. Hence **the original case-1500 parent is equisatisfiable with
this exact negative+D residual**. This is a rigorously checked semantic
reduction, not a claim that the residual is UNSAT or easier by measurement.

A second independent DRAT-verified UNSAT result on that residual would close
case 1500 exactly once. UNKNOWN or SAT on it gives no exclusion. **No residual
solver run occurred**: its attempted launch was refused before execution because
three solver processes were already active under the shared cap. Until a real
residual verdict exists, no production ledger is changed and the certified
positive branch is not counted as one of the 8,061 hard-parent closures.

## Reproduction

From this member directory:

```sh
python3 build_d_union.py
python3 independent_check.py
python3 build_branches.py
ROOT=$(cd ../../.. && pwd)
export LEAN_PATH="$ROOT/lean:$LEAN_PATH"
lean D2Outside.lean

# Fresh bounded solving (not needed to replay the retained certificate):
bash run_branch.sh pos

# Direct exact replay of the retained raw proof:
bash replay_branch.sh pos
```

`run_pilot.sh` records how the unrestricted full-D2 formula produced UNKNOWN;
its output is not a certificate. `manifest.json`, `branches-manifest.json`,
`independent-check.json`, `build.log` and `branches-build.log` give the machine
checks and exact clause counts. No production source or ledger was modified.
