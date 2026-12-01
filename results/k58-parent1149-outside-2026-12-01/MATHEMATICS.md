# Parent 1149: exact Lemma-D outside-union strengthening

## Scope and outcome

The new mathematical and encoding artifacts below are checked, but **parent
1149 is not excluded**. Five fresh CaDiCaL runs returned UNKNOWN at their
600-second limits. All incomplete traces were deleted. No ledger or production
source was changed. This is a structural strengthening with exact semantics,
not a solver-success claim.

The independently audited open parent is

```text
P = row.cnf + the 47 case_pins(1149)
p cnf 17847 169386
SHA256 b521d40df62c80ed6437892b27ef763f8dd66ec4851dc408c27f387263a5ee17
```

The case is `('555',(1,3,6,7,12),(32,35,36,37,38),(44,46,47,48,49))`.
Let

```text
Z = {0,1,3,6,7,12,32,35,36,37,38,44,46,47,48,49},  |Z|=16
B = {16,...,29}
S = B\{17}                                        |S|=13
U = {2,4,5,8,9,10,11,13,14,15,30,31,33,34,39,40,41,42,43,
     45,50,51,52,53,54,55,56,57}                  |U|=28.
```

The builder and independent verifier re-read the source units and root
triangles and check:

* `Z=N_1(17)`: its positive edge literals are units, the other non-arm
  positions have negative case pins, and colour-1 edges from 17 to the arm are
  forbidden by root triangles;
* any distinct `x,y∈B` have a non-colour-1 edge, by their root triangle;
* if `x∈S`, then `N_1(x) ⊆ Z∪U`: outside `Z∪U` only arm positions remain,
  where the previous item forbids colour 1 (and the diagonal is not a
  neighbour).

No perfect-balance assumption is used.

## Pair constraints (D2)

For distinct `x,y∈S`, the vertices `17,x,y` are distinct and pairwise
non-colour-1 joined. The new Lean theorem
`K58.triple_restricted_outside_three` proves

```text
3 ≤ |(N_1(x)∩U) ∪ (N_1(y)∩U)|.
```

Internally it first uses `no_two_near_copy` to prove that the unrestricted
outside-difference union cannot have size at most two, and then maps those
differences into `U`. No distinct-colours-at-17 premise is required: this uses
the pairwise-triple rotation in the completed Lemma-D theorem.

There are `C(13,2)=78` such pairs. In the exact formula, for each `z∈U`,
a fresh `q_z` satisfies

```text
q_z ↔ (col(x,z,1) ∨ col(y,z,1))
```

using `(-q_z,a,b),(-a,q_z),(-b,q_z)`. A fresh PySAT sequential counter imposes
at least three of the 28 indicators. Each OR definition was checked
structurally and over its complete eight-row Boolean truth table. All 78
counter networks are isomorphic after explicit renumbering. For the canonical
network, all `C(28,0)+...+C(28,3)=3683` assignments through weight three were
decided independently, rejecting weights below three and accepting weight
three; every larger weight and random boundary patterns were also tested.

Exact target:

```text
out/case1149-D2-outside3.cnf
p cnf 25881 185922
SHA256 1ea6cf986a5a46743b55f96054016ff1eb23233ae8a23d31f934548621d8cfac
```

It has the exact 169,386-clause parent prefix and 16,536 new clauses.

### Sharp aggregate incidence consequence

Two additional Lean theorems aggregate the 78 inequalities without inventing a
new colouring hypothesis. `sum_cards_twenty_five_of_pairwise_union_three`
proves for arbitrary finite sets `O_i`, indexed by a 13-set,

```text
(∀ distinct i,j, |O_i ∪ O_j| ≥ 3)  ⇒  Σ_i |O_i| ≥ 25.
```

If all sizes are at least two the sum is at least 26. If a chosen set is a
singleton, the other twelve sizes are at least two and the sum is at least 25.
If it is empty, the other twelve sizes are at least three. Consequently
`outside_sender_family_incidence_twenty_five` gives at least **25** incidences
in the parent-1149 restricted sender/outside incidence table.

The bound is sharp as a finite-set theorem: `sharpness_check.py` verifies one
singleton `{0}` and twelve disjoint pairs `{1,2},...,{23,24}`. Pair-union sizes
are three when the singleton is involved and four otherwise; the total is 25.
This is an abstract sharpness witness, **not** a K58 colouring or evidence of
physical realizability. The final CNF below does not add a separate global-25
counter; the 25 result is a new independently checked structural corollary.

## Guarded rainbow triples (D3)

For every unordered triple `{x,y,w}⊂S`, write `a,b,d` for its three edge
colours at 17. If `{a,b,d}={0,2,3}`, the active colour set and partner map in
Lemma D satisfy every off-diagonal, non-c and size-three hypothesis. Since
`|Z|=16`, `K58.lemmaD_three_restricted_outside_eight` gives

```text
8 ≤ |(N_1(x)∩U) ∪ (N_1(y)∩U) ∪ (N_1(w)∩U)|.
```

There are `C(13,3)=286` triple blocks. Six product variables encode the six
bijections from the three senders to colours `(0,2,3)`, and `r` is exactly
their OR. Thus `r` holds exactly when the three non-c edge colours are a
rainbow. Every cardinality clause `C` of an at-least-8 network is emitted as
`(-r)∨C`. When `r` is false the guarded clauses are satisfied; when `r` is
true they are exactly the needed counter.

The audit checked all 1,716 product definitions, 286 rainbow ORs, 8,008
ternary neighbourhood ORs, all 286 normalized counters and all fresh-variable
allocations. It tested all 27 colour patterns and 25,075 active counter
boundaries. The complete deterministic low-counter test covers weights zero
through four; tests at weights five through seven are randomized and are not
claimed exhaustive. This is explicitly a finite encoding audit, not a SAT
proof of the parent.

Exact stronger target:

```text
out/case1149-D23-rainbow-full.cnf
p cnf 81651 314908
SHA256 687e7eb935cb89252a0c51ce08cdd5cd5b587f93f7b12caa322dac86d0b57758
```

It has the exact pair formula as its first 185,922 clauses, followed by
128,986 D3 clauses (145,522 additions over the parent).

## Why an eventual UNSAT would transport to P

Suppose `P` has a model. For every pair, the proved D2 lower bound supplies
three witnesses in `U`; assign each OR indicator by its definition and choose
counter auxiliaries using the exact at-least-3 semantics. For each triple,
assign products, rainbow and OR indicators by their definitions. If rainbow
is false, guarded counter clauses hold trivially. If rainbow is true, the
proved D3 lower bound supplies eight witnesses and exact counter semantics
provides the auxiliaries. Therefore the model extends to each strengthened
formula. Hence a complete DRAT-verified UNSAT proof against either exact CNF
would refute `P`. Conversely, projecting a strengthened model gives a parent
model. No such UNSAT verdict was obtained here.

## Additional checked formulas (all inconclusive)

The earlier high-overlap shadows were built first and are strictly weaker than
the full D2 outside bound:

```text
case1149-x18-atmost14.cnf  eb5335d50af838914ff3379255973d7f5dd2d67eacae8a0affc5f673934c4516
case1149-x19-atmost14.cnf  87bfb214a3f171ad84daa305c450f8274fc62cbc5358140c69da0e7ad7554263
case1149-D2-clique13.cnf   a898122831dc8480e835c078489d6997bb875cad84b71c39b7c64ee980133fc1
case1149-D2-unsplit.cnf    c024db7aa216a64e975b572f251e3cf4fcb9560fd8dc19044cab092b914f45b9 (not run)
```

The first two each add 16 clauses expressing overlap at most 14. The clique
formula adds 19,968 direct 30-literal clauses forbidding overlap at least 15 at
both members of every pair in `S`. Their guard semantics and parent identity
are in `manifest.json` and `build_d_guards.py`. They are not presented as new
exclusions either.

## Solver record and unchanged state

CaDiCaL 2.1.2 was run with `-t 600` and an external 660-second watchdog, at
most two processes at once:

| formula | result | return code | trace |
|---|---|---:|---|
| x18 at-most-14 | UNKNOWN, no `s` verdict | 0 | incomplete, deleted |
| x19 at-most-14 | UNKNOWN, no `s` verdict | 0 | incomplete, deleted |
| D2 high-overlap clique13 | UNKNOWN, no `s` verdict | 0 | incomplete, deleted |
| D2 outside-at-least-3 | UNKNOWN, no `s` verdict | 0 | incomplete, deleted |
| D2+guarded-D3 full | UNKNOWN, no `s` verdict | 0 | incomplete, deleted |

Thus the second-sender state remains **65,790 exclusions / 28,738 effective
cases remaining / 8,061 open hard parents**, and the frozen cover remains
**101,594 CERTIFIED / 11,585 OPEN**. There is no row, profile, Lemma-L,
cover or Ramsey conclusion.

## Reproduction

From this directory:

```sh
python3 build_d_guards.py
python3 build_outside.py
python3 verify_outside.py
python3 sharpness_check.py
python3 final_check.py

ROOT=$(realpath ../../..)
export LEAN_PATH="$ROOT/lean:$LEAN_PATH"
lean -j1 Parent1149D.lean
```

`outside-verify.json`, `outside-verify.log`, `lean-build.log`, and the complete
`logs/*-cadical.log` contain the actual check and timeout outputs.
`final_check.py` rechecks all identities, all five UNKNOWN records, disposal of
incomplete traces, the six allowed axiom lines, and that 1149 was not in the
prior 65,790-case closure union.
