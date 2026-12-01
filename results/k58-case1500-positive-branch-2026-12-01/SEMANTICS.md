# Exact full-D2 formula for second-sender case 1500

## Status

The full-D2 formula is built and its extension semantics are checked. **There is
no solver verdict or exclusion yet.** The builder is `build_d_union.py`; the
machine-readable identities are in `manifest.json`.

An initial draft counter was inspected before solving and found to have the
wrong polarity (at most two positive union variables). It was deleted without
being run. The current formula instead puts negated variables into the counter,
as proved below.

## Exact parent

The parent is exactly `row.cnf + 47 units` for case 1500 of row
`00457a253b04`, with SHA-256
`56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e`.
This matches the formula identity in the earlier 600-second UNKNOWN record;
that attempt supplies no evidence. The new formula contains no caps, placement
pin, negated-placement clause, lex leaders or unsupported case transfer.

The case tuple and fixed 16-point colour-1 neighbourhood are

```
shape=555
A=(1,3,6,7,12)
C=(32,34,35,36,37)
D=(44,45,47,48,49)
Z17={0,1,3,6,7,12,32,34,35,36,37,44,45,47,48,49}.
```

The builder checks all 43 case indicators, four sender guards and the fixed root
unit at 17. It also checks the root colour-1 units and root triangle clauses for
all three edges among 17,18,19. Therefore these vertices are pairwise non-
colour-1 joined in every physical parent model.

## New constraint from Lemma D

Write `Zv=N_1(v)`. The contrapositive of `K58.no_two_near_copy`, with centre 17
and partners 18,19, is

```
3 <= | (Z18 \ Z17) union (Z19 \ Z17) |.                         (D2-out)
```

This is the whole outside-union consequence, not just the weaker exclusion of
two overlaps of size at least 15. It subsumes that exclusion: with `|Z17|=16`
and the degree cap 16, two such overlaps leave at most two outside points. The
direct statement (D2-out) itself needs no partner-degree calculation.

Vertices 17,18,19 cannot belong to this outside union: neighbourhoods exclude
their own centres and the three central joining edges are non-colour-1. Thus the
39 vertices outside `Z17 union {17,18,19}` are exactly the possible contributors.

## OR layer

For each candidate `v`, let `a_v` and `b_v` be the physical colour-1 literals on
`(18,v)` and `(19,v)`. Three clauses with a fresh variable `q_v`,

```
(-a_v or q_v), (-b_v or q_v), (a_v or b_v or -q_v),
```

hold exactly when `q_v <-> (a_v or b_v)`. The builder exhausts all eight truth
patterns for every one of the 39 candidates. Hence `q_v` is precisely membership
of `v` in `(Z18\Z17) union (Z19\Z17)`.

## At-least-three counter and polarity

The counter inputs are **`-q_v`, not `q_v`**. There are 39 inputs, so

```
# {v : q_v is true} >= 3  <=>  # {v : -q_v is true} <= 36.
```

A generalized Sinz counter enforces at most 36 true negated inputs. For ordinary
inputs `x[0..n-1]` and a bound `k`, its state `s[i,j]` represents "prefix
`x[0..i]` has at least `j` true inputs" (`i<n-1`, `1<=j<=k`). Input and carry
clauses are

```
x[i] -> s[i,1],                 s[i-1,1] -> s[i,1],
x[i] & s[i-1,j-1] -> s[i,j],   s[i-1,j] -> s[i,j]  (j>1).
```

For all `i=1..n-1`, an overflow clause forbids `x[i] & s[i-1,k]`.

If `k+1` inputs were true and the last two occurred at indices `b<c`, induction
through those clauses gives `s[c-1,k]`; the overflow clause at `c` contradicts
`x[c]`. Conversely, with at most `k` true inputs, setting every `s[i,j]` to its
prefix-count predicate satisfies every clause. Thus the counter is satisfiable
over its existential states exactly when at most `k` inputs are true. Applied
with `k=36` and inputs `-q_v`, this is precisely (D2-out).

The implementation is additionally exhaustively checked for `n=1..6` and every
`k=1..min(n,3)`: for every input assignment and every state assignment, the CNF
accepts exactly the input assignments with at most `k` true inputs. This includes
the dual-at-least-three instances `(n,k)=(4,1),(5,2),(6,3)`. The canonical
prefix-count assignment is separately checked as an explicit extension witness.

## Formula identity and implication

`out/case1500-D2-union-ge3.cnf` has SHA-256
`737ca07694afbfa1967300e56029ac5959e12464dd8cd9ee24dae616c6e7aca3`,
19,254 variables and 172,206 clauses. Its first 169,386 clauses are exactly the
plain parent. The additional 2,820 clauses are 117 OR-definition clauses and
2,703 counter clauses. Variables 17,848--17,886 are the 39 `q_v`; variables
17,887--19,254 are fresh counter states, disjoint from every parent variable.

Every physical model of the parent also models a good triangle-free colouring
of `K58`, so it satisfies (D2-out). Assigning the fresh OR variables and counter
states by their defining predicates therefore extends every parent model to the
strengthened formula. Consequently, an independently replayed UNSAT DRAT proof
for this exact strengthened formula proves the original case-1500 parent UNSAT.
SAT or UNKNOWN on the strengthened formula gives no parent conclusion either way.

A valid result would close **one** open hard parent. Until such replay exists,
second-sender accounting remains exactly 65,790 exclusions / 28,738 effective
cases remaining / 8,061 open hard parents; the frozen cover remains unchanged.
