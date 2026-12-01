# Row 06861: pairwise and global outside-union consequences of Lemma D

## Scope

This note proves two constraints on every model of the exact frozen parent
`90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae`.
It does not assert a row exclusion. The formula built from them also contains
`C18`; unless a complete DRAT-verified UNSAT proof is obtained, its status is
only *exactly encoded, semantically valid strengthening*.

## Notation and fixed geometry

Write $c=1$, $Z_v=N_1(v)$, $B=\{17,\ldots,32\}$, and
$$M=Z_{17}=\{0,1,3,7,12,33,34,35,36,37,47,48,49,50,51\},\qquad |M|=15.$$
The builder checks the 57 positive/negative units which pin this equality,
not merely containment. It also checks the colour-1 units from the root $0$
to $B$ and the colour-1 triangle clauses. Consequently, in every parent model,
any distinct $x,y\in B\setminus\{17\}=\{18,\ldots,32\}$ make $17,x,y$
pairwise non-colour-1 joined.

Let
$$U=V\setminus(M\cup B).$$
Explicitly, $U$ is
$$\{2,4,5,6,8,9,10,11,13,14,15,16,38,\ldots,46,52,\ldots,57\},$$
so $|U|=27$. For any $x\in B\setminus\{17\}$, the root triangle at $0,x,z$
forbids $1$ on $xz$ for every $z\in B\setminus\{x\}$, and $x\notin Z_x$.
Thus $Z_x\subseteq M\cup U$. This is a property of every parent model, not an
extra clipping or cap.

## Pairwise bound

For each distinct $x,y\in\{18,\ldots,32\}$, the independently verified
`K58.triple_union_bound_58` gives
$$19\le |Z_{17}\cup Z_x\cup Z_y|
 =15+|(Z_x\cup Z_y)\setminus M|.$$
Since both neighbourhoods lie in $M\cup U$, equivalently
$$\boxed{|(Z_x\cap U)\cup(Z_y\cap U)|\ge4.}\tag{P}$$
This holds for **all 105 pairs**, regardless of criticality or near-copy
status. It strictly extends the idea of excluding only two near copies.

The CNF introduces, for each pair and each $z\in U$, a fresh variable $q_z$
with exactly the three clauses of
$$q_z\leftrightarrow(\operatorname{col}(x,z)=1\ \lor\
 \operatorname{col}(y,z)=1),$$
and a sequential-counter encoding of $\sum_{z\in U}q_z\ge4$.
The definition is an equivalence, not one-way clause inclusion.

## Global $D_3$ bound

At $17$, the three non-colour-1 neighbourhood degrees partition the
$58-1-15=42$ vertices outside $\{17\}\cup M$. Every colour degree is at most
16 by the Ramsey degree cap. Hence each of colours $0,2,3$ occurs: if one did
not, the other two degrees would sum to at most $32<42$.

Choose $p_d\in\{18,\ldots,32\}$ with $\operatorname{col}(17,p_d)=d$ for
$d\in\{0,2,3\}$. They are distinct because their colour classes at $17$ are
disjoint. `K58.lemmaD_three_58` applies directly at centre $17$ (no
partner-partner non-colour-1 hypothesis is needed) and yields
$$24\le|M\cup Z_{p_0}\cup Z_{p_2}\cup Z_{p_3}|.$$
Subtracting the disjoint 15-point base $M$ and enlarging the outside union to
all senders therefore gives
$$\boxed{\left|U\cap\bigcup_{x=18}^{32}Z_x\right|\ge9.}\tag{G}$$
No arbitrary selection of a preassigned rainbow triple is made in the proof:
existence of one representative in each colour is proved above from the degree
sum and cap.

The CNF introduces, for every $z\in U$, a fresh $r_z$ with the exact 16-clause
equivalence
$$r_z\leftrightarrow\bigvee_{x=18}^{32}(\operatorname{col}(x,z)=1),$$
and a sequential counter for $\sum_{z\in U}r_z\ge9$.

## Why adding the clauses preserves the decisive target

Both (P) and (G) are consequences of the frozen parent's semantics. Therefore
`parent + C18 + (P) + (G)` is satisfiable exactly when `parent + C18` is.
The already documented `C18` reduction says that the latter is
satisfiability-preserving for the row: if the row has a model, at most one
vertex in the orbit $\{18,25,27,29,32\}$ fully contains $M$, so some placement
of the symmetry gives a model with `C18`; conversely it extends the parent.
That pre-existing symmetry bridge is not used as a new DRAT claim here and
would still need independent review before any row ledger change.

If the strengthened target is proved UNSAT, the implication is: no model of
`parent+C18`, hence no row model, by the cited bridge. A proof only against a
weakened/capped target would not give this implication; none is constructed.

## Formula identity and semantic delta

The source is exactly
`results/k58-wall-16161411-near-copy-2026-12-01/parent-plus-Clause18.cnf.gz`.
Its decompressed SHA-256 is
`e6943dd2e35b562348c3c67dc96a8dcea2819534a21876471a06f9e3bd471305`.
The builder removes `C18` in a scratch copy and confirms that the remaining
file has the frozen-parent hash above. Every source clause then appears
unchanged and in the same order as a prefix of the new formula.

Exact target `work/06861-c18-dpair-dglobal.cnf`:

* 32,217 variables (all variables above 19,533 are fresh definitions/counters);
* 210,913 clauses = 184,336 source + 25,830 pairwise + 747 global;
* 3,953,912 bytes;
* SHA-256 `559ae7ea54b135778a30aa4e81e7641253f6155cf1dfc1172b5384131b9bf505`.

The added semantic delta is exactly (P) for all 105 unordered pairs and (G),
with existentially defined OR/counter auxiliaries. No bare-parent or C18
clause is capped or removed. The cardinalities are at-least bounds derived
from D, not solver assumptions, support-table additions, or perfect balance.

## Independent checks and current limit

Run from this member directory:

```sh
python3 build_dpair.py
python3 verify_dpair.py
```

The second script independently reads both CNFs, verifies their SHA-256 and
prefix relation, reconstructs every OR equivalence and all counter networks,
and checks the pair counter on all
$\binom{27}{0}+\cdots+\binom{27}{4}=20,854$ boundary assignments (plus random
higher assignments). It checks the global network on the same low boundary,
every cardinality 0..27, and randomized 8/9-boundary assignments. Its retained
`work/verify-encoding.json` says PASS.

These finite encoding checks are not a proof that the row is UNSAT or SAT.
Any solver `UNKNOWN` remains inconclusive; only a complete DRAT replay against
the exact file named above can support an exclusion.

## Exact separation from the old overlap-15/full-copy conditions

The following abstract set pattern makes the new content explicit. Let
$m_1,m_2\in M$ be distinct and let $a,b,c$ be three distinct points outside
$M$. Put
$$Z_x=(M\setminus\{m_1\})\cup\{a,b\},\qquad
 Z_y=(M\setminus\{m_2\})\cup\{b,c\}.$$
Both sets have 16 points and overlap $M$ in exactly 14 points. Their outside
sets have union $\{a,b,c\}$ of size three. Thus the old two-overlap-15 (and, a
fortiori, two-full-copy) hypotheses do not hold, and an outside-union-at-most-2
condition does not hold either. Nevertheless the triple union has only
$15+3=18$ points, so (P) excludes precisely this additional pattern by requiring
an outside union of at least four. This is only an exact abstract set example,
not a purported good colouring or a solver model.

### Formal statements

`WallRowD.lean` independently proves all three relevant set/cardinality steps:
`triple_restricted_outside_four`, `lemmaD_three_outside_nine`, and
`lemmaD_three_family_restricted_nine`. The last has explicit representative
and arbitrary-sender-family hypotheses, so the enlargement used for (G) is not
left as an informal step. Reproduce with:

```sh
ROOT=$(git rev-parse --show-toplevel)
export LEAN_PATH="$ROOT/lean:$LEAN_PATH"
lean -o WallRowD.olean WallRowD.lean
```

The retained output lists exactly the three permitted axioms for each theorem.

## Complete guarded rainbow-triple family used by the final target

The single global bound (G) only enlarges one existentially selected rainbow
triple to all senders. The final target keeps (G) but also encodes the stronger
local statement for every unordered triple $17<x<y<z\le32$:
$$\operatorname{col}(17,x),\operatorname{col}(17,y),
 \operatorname{col}(17,z)\ \text{pairwise distinct}
 \quad\Longrightarrow\quad
 |(Z_x\cup Z_y\cup Z_z)\cap U|\ge9.\tag{F}$$
Every edge here is non-colour-1, so the three colours must be $0,2,3$ in one of
six orders. For each order $o$, a fresh product variable $t_o$ is defined by an
exact four-clause equivalence with the conjunction of its three edge literals.
A fresh $r$ is defined by an exact seven-clause equivalence with
$t_0\lor\cdots\lor t_5$. Thus $r$ says precisely that the triple is rainbow,
under the parent's exactly-one-colour constraints. No preselected orientation
or single blocking clause is used.

For each triple and $z\in U$, another exact four-clause equivalence defines
$q_v\leftrightarrow(col(x,v)=1\lor col(y,v)=1\lor col(z,v)=1)$ for $v\in U$.
Every clause of a fresh $\sum_z q_z\ge9$ sequential-counter network
is prefixed by $\neg r$. When $r$ is false these clauses are satisfied; when
$r$ is true they are exactly the counter network. This gives precisely the
implication (F), and `lemmaD_three_family_restricted_nine` proves its
mathematical validity for each triple.

The final formula `work/06861-c18-dfull.cnf` has:

* the entire 210,913-clause (P)+(G) target unchanged as a prefix;
* 455 fresh 454-clause guarded rainbow blocks, 206,570 further clauses;
* 121,397 variables and 417,483 clauses, 8,709,332 bytes;
* SHA-256 `be4d419509323419c4612a47ca78bd9c24fd1cfcf466b6ac2c6894813dd70883`.

`verify_dfull.py` independently checks all source prefixes and all 455 exact
block structures, all 89,180 fresh variables, all six products/rainbow
indicators, every guarded counter, all 27 one-hot colour patterns, both values
of each rainbow indicator, the complete low boundary of an active counter, and
randomized 8/9 and higher boundaries. See `work/verify-dfull.json`: PASS. This
is the only intended pilot input; the smaller intermediate target has not been
run by this member.
