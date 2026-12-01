# Selected-degree refinement of Lemma D: verified structural consequences

## Result

This direction proves a stronger, order-independent form of Lemma D and new
`K58` exclusions. The main novelty is a bound on the **union** of the outside
additions from a rainbow family, retaining the actual degrees of the selected
colours. No parent closure, profile exclusion, Lemma L, cover change, or solver
verdict is claimed.

The complete Lean source is `work/RefinedRainbow.lean`; its nine axiom reports
are in `work/RefinedRainbow-build.log`. All nine declarations use only
`[propext, Classical.choice, Quot.sound]`.

## 1. Main inequality

Fix a triangle-free four-colouring, a colour `c`, and write
`Z_v = N_c(v)`. Let `p_d`, for `d ∈ D`, be partners at `x` with distinct
colours `col(x,p_d)=d≠c`. Set

- `a_d = deg_d(x)`;
- `B_d = Z_(p_d) \ Z_x`;
- `C_d = Z_(p_d) ∩ N_d(x)`;
- `O = union_(d∈D) B_d = (union_(d∈D) Z_(p_d)) \ Z_x`.

The endpoint refinement gives

    a_d ≤ 11 + |C_d|.                                              (1)

Every `C_d` is contained in `B_d`: a member has colour `d≠c` at `x`, so it does
not belong to `Z_x`. Moreover the sets `C_d` are pairwise disjoint, because
their members lie in disjoint colour neighbourhoods of `x`. Hence

    sum |C_d| = |union C_d| ≤ |O|.                                (2)

Summing (1) and using (2) proves the main theorem:

    sum_(d∈D) a_d ≤ 11 |D| + |O|.                                  (3)

This uses no upper or lower bound on the order of the colouring. In particular,
it does **not** follow by adding the coarse bounds on `|B_d|`: that addition
loses the fact that the `C_d` are disjoint and counts a point common to two
outside additions twice.

The Lean declaration is `K58.lemmaD_refined_outside`. Two immediate forms are
also checked:

    (sum a_d) + |Z_x| ≤ 11k + |Z_x ∪ union Z_(p_d)|,       k = |D|;

    (sum a_d) + sum |Z_(p_d) ∩ Z_x|
        ≤ 11k + sum |Z_(p_d)|.

They are respectively `K58.lemmaD_refined` and
`K58.lemmaD_refined_overlap`. The second uses only the additional elementary
facts `|O| ≤ sum |B_d|` and `|B_d| + |Z_(p_d) ∩ Z_x| = |Z_(p_d)|`.

All partner hypotheses are explicit in the Lean statement. There is no
requirement on edges between distinct partners, and no dummy diagonal entry is
inspected. In particular, `x≠p_d` and the edge-colour identities are premises,
not inferred from diagonal colours.

## 2. Exact comparison with the previously proved Lemma D

Let the three non-`c` colours be split into the selected family `D`, of size
`k`, and its passive complement `P`, and write `b = sum_(d∈P) deg_d(x)`.
At order `n`, the degree sum gives

    |Z_x| + sum_(d∈D) a_d + b = n-1.

Since `P` has `3-k` colours, `b≤16(3-k)`. Substitution in the full-union form
above gives

    n+5k ≤ 49 + |Z_x ∪ union Z_(p_d)|,

which is exactly the old Lemma D bound, rather than a replacement assumption.
More precisely, the refined lower bound exceeds the old lower bound by exactly

    16(3-k) - b.

Thus the gain is zero for `k=3`, is `16-b` when `k=2` has one passive colour
`d=b`, and is `32-b` when `k=1` has two passive colours of total degree `b`.
No truncation is involved in the Lean inequalities.

## 3. New pair slack formula at K58

For two partners `p,q` at `x`, put `d=col(x,p)`, `e=col(x,q)`, and assume
`c,d,e` are distinct. Let `f` be the fourth colour. Define

    O = (Z_p \ Z_x) ∪ (Z_q \ Z_x),   U = Z_x ∪ Z_p ∪ Z_q.

The two-colour specialization `K58.lemmaD_refined_two_outside` gives

    deg_d(x)+deg_e(x) ≤ 22+|O|.

At `K58`, the four colour degrees sum to 57. Therefore

    deg_c(x)+deg_d(x)+deg_e(x)+deg_f(x)=57

and `|U|=|Z_x|+|O|` yield the nontruncating checked formula

    35 ≤ |Z_x| + deg_f(x) + |O|,

which is `K58.lemmaD_refined_pair_slack_58`. Equivalently,

    |U| ≥ 35-deg_f(x).

The previous `D2` bound says only `|U|≥19`, so the gain is precisely
`16-deg_f(x)`.

### 3.1 Low passive colour

If `deg_f(x)≤14`, then `|U|≥21`. This is
`K58.lemmaD_refined_pair_low_passive_58`. A direct new exclusion follows:
two active partners cannot both overlap `Z_x` in at least 14 points
whenever the fourth, unselected colour is noncritical. Indeed, the degree cap
16 makes each outside addition have at most two points, so `|O|≤4`, whereas
`|Z_x|≤16` and `|U|≥21` require `|O|≥5`. This is
`K58.no_pair_low_passive_overlap_fourteen_58`. It applies even when
`|Z_x|=16`, so it is outside m2's new low-base exclusion (which assumes
`|Z_x|≤14`).

### 3.2 Two low colours

If both `deg_c(x)≤14` and `deg_f(x)≤14`, then `|Z_x|≤14` and the pair slack
formula gives

    |O| ≥ 7.

Consequently `|O|≤6` is impossible. These are
`K58.lemmaD_refined_pair_two_low_58` and
`K58.no_pair_two_low_outside_six_58`. This is a genuinely union-sensitive
exclusion: even if the sums of the separate endpoint bounds were satisfied,
two overlapping outside additions might have small union. The old coarse `D2`
argument at a base of size 14 excludes only `|O|≤4`.

A vertex with at most two critical degrees has at least two distinct colours
with degrees at most 14. Choose these as `c,f`, and choose the partners in the
remaining two colours. Thus every such constellation at a would-be Lemma L
counterexample obeys the seven-point outside condition. This strengthens the
available constraint; it does not prove that those constellations can be
assembled globally and therefore does not prove Lemma L.

## 4. Exact improvement on the eleven root profiles

For each row, choosing `f` as a minimum-degree colour gives the following best
full-union bound. The other two active classes are nonempty in all eleven
profiles, so this is an arithmetic comparison of applicable partner instances,
not a claim that a parent witnesses a particular labelled pair.

| profile | refined pair bound | old `D2` | gain |
|---|---:|---:|---:|
| (15,14,14,14) | 21 | 19 | 2 |
| (15,15,14,13) | 22 | 19 | 3 |
| (15,15,15,12) | 23 | 19 | 4 |
| (16,14,14,13) | 22 | 19 | 3 |
| (16,15,13,13) | 22 | 19 | 3 |
| (16,15,14,12) | 23 | 19 | 4 |
| (16,15,15,11) | 24 | 19 | 5 |
| (16,16,13,12) | 23 | 19 | 4 |
| (16,16,14,11) | 24 | 19 | 5 |
| (16,16,15,10) | 25 | 19 | 6 |
| (16,16,16,9) | 26 | 19 | 7 |

The seven weak profiles all gain at least two. The script independently checks
all choices of distinct base/passive colours, not just the displayed optimum.
For weak rows with the two smallest colours chosen as base and passive, it also
checks the derived outside requirement of at least seven.

In particular, this supplies a new exact constraint relevant to wall profile
`(16,16,14,11)`, but no row-specific encoding, support-table transport, C18
run, or wall closure was attempted here.

## 5. Independent finite checks

`work/check_refined_rainbow.py` replays the outside, full-union, and overlap
inequalities independently on the existing exact good `K40` and `K41`
colourings. Their input identities are

- `model_40p.json`: SHA-256
  `9efccb9efa79a432af194af4682c9c4efb1395aa707fa344ccea8086cc3ba5c0`;
- `model_41d.json`: SHA-256
  `3eaedbbb1637873786c6c3629ff0ed1c4f09f5e797f7c056c33326118fc8eb05`.

The checker verifies completeness and triangle-freeness of every input before
use. It evaluates **400,100 rainbow instances**, each in all three forms:

- `K40`: 4,680 one-colour, 44,748 two-colour, 140,556 three-colour instances;
- `K41`: 4,920 one-colour, 48,414 two-colour, 156,782 three-colour instances.

All passed. It also confirms that the refined lower bound is never below the
coarse Lemma D bound; the maximum observed gain for three selected colours is
zero, as predicted. Minimum outside slack was respectively `0,5,9` for
`k=1,2,3` in both models. These are consistency checks on small models, not
proofs or `K58` existence claims.

Two abstract finite-set equality examples check the pair arithmetic:

1. Base 15, selected degrees 14 and 14; two 16-point partner sets with
   overlap 13 and disjoint three-point additions give outside union 6 and
   full union 21, against old `D2` lower bound 19.
2. Base and passive degrees 14; outside additions of sizes 4 and 3 are disjoint,
   giving outside union 7 and full union 21.

The second example meets the new two-low outside bound with equality. Such
examples delimit only set arithmetic; they are expressly **not colourings** and
do not establish sharpness of the full colouring theorem.

Full machine-readable output is `work/refined-rainbow-checks.json`, and the
console replay is `work/check-refined-rainbow.log`.

## 6. Reproduction

From this member's directory run:

```sh
bash work/verify.sh
```

This compiles the source against the existing `lean/K58/LemmaD.lean`, checks
nine exact foundational-axiom lines, rejects unexpected Lean diagnostics,
runs all finite checks, and rejects `sorry`, `native_decide`, `axiom`, or
`opaque` declarations. The imported Lemma D input had SHA-256
`353c885acb946e70b10daef69de7ffb04175e6d19b57986a29b3da25656093c3`.

No production Lean file or production ledger was modified. Integration into
the root build, if wanted later, requires only adding this independent module
after `K58.LemmaD`; there is no dependency on Theorem C or parent encodings.
No DRAT artifact was generated because this direction did not run a SAT solver.

## 7. Scope and gaps

- Lemma L remains unproved. The overlap and outside lower bounds constrain
  individual rainbow constellations but do not by themselves supply a global
  contradiction for any of the seven weak profiles.
- No unresolved frozen parent or second-sender case is excluded here.
- The certified/open totals remain exactly **101,594 CERTIFIED / 11,585 OPEN**;
  the distinct second-sender state remains **65,790 exclusions / 28,738
  effective cases / 8,061 open hard parents (67 direct closures)**.
- The word “best” in the profile table means best choice of the fourth passive
  colour for this bound alone. It is not a claim of global tightness.
- The abstract set examples are arithmetic boundaries, not good colourings, and
  the small models do not witness `K58` or any frozen parent.
