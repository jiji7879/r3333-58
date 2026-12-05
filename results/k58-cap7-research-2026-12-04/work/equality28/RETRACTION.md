# Equality-28 claim: withdrawal and exact correction

## Status

**The claimed 27-site bound, the exclusion of union 28, and the corollary
`q(U,X)+q(V,X) >= 12` are withdrawn.** The common-site union-28 branch remains
open at the level of this argument. No full graph counterexample is claimed.
The attempted proof must not be used in the signature work or any later closure.

## The error

In `lemma.md` §2, `M` consists of vertices red to none of `U,V,X`. Therefore
`X` is not in `M`. Inclusion-exclusion gives

    |M| = 58 - 3 - (42-q(U,X)-q(V,X)) = 13+q(U,X)+q(V,X) = 17+s.

Every comparison following equation (13) must use 17+s occurrences of an
`M`-vertex, not 16+s. The draft and its checker subtracted `X` a second time.
With the correct cardinality, the equations yield

    a0 = g.

This has a direct explanation: `g` counts elements of `P\R(X)` belonging to
no chart, and those are precisely the `M`-vertices with `K_m = 0`.

Thus the identities impose only `g >= 0`. They leave the older weak bounds

    |union A_i| = 18+s-g <= 18+s <= 28,
    s >= 11+g+a3+3a4-beta >= 7, so q(U,X)+q(V,X) >= 11.

They do not derive `g >= 1`, a 27-site bound, or `q(U,X)+q(V,X) >= 12`.

## Independent arithmetic check

`check_counts.py` now solves the corrected system and enumerates the same
exploratory box. It finds 21 nonnegative integer systems. The following five
have union 28 and satisfy all six double-count identities:

| s | beta | g | a3 | a4 | (a0,a1,a2,a3,a4) | union |
|---:|---:|---:|---:|---:|---|---:|
| 10 | 1 | 0 | 0 | 0 | (0,6,21,0,0) | 28 |
| 10 | 2 | 0 | 1 | 0 | (0,7,19,1,0) | 28 |
| 10 | 3 | 0 | 2 | 0 | (0,8,17,2,0) | 28 |
| 10 | 4 | 0 | 0 | 1 | (0,8,18,0,1) | 28 |
| 10 | 4 | 0 | 3 | 0 | (0,9,15,3,0) | 28 |

For example the first has `|M|=27`, incidence count `6+2*21=48`, pair count
`C(6,2)*0+C(21,2)=21=20+beta`, four triple charts, and one quadruple chart.
These are arithmetic survivors, not claims of existence of the full red graph.

The old `checks/counts.log` and `package-equality28.log` are retained as raw
records of the failed checks. Their `g >= 1` assertion is not evidence because
their script hardcoded the same wrong 16+s cardinality. The fresh corrected
run is `checks/correction-counts.log`.

## Related independent issue

The separate assertion `60+a_c(y)=70` at every vertex is also wrong: the two
types of vertex in a balanced link are counted across 15 different links.
Only the average of `a_c(y)` over `y` is 10, and only the averaged local sum
is 70. The global identity `sum_{yz in E_c}q(y,z)=2030` remains valid, as do
`60+a_c(y)` pointwise and `sum_c a_c(y)=30`.

General cap-7 remains open. The earlier claim that no common exterior site can
exist was already retracted and is not revived here.
