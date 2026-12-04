# Audit note (m1, swarm smx9keh5x, direction d6)

Independent replays run in this session, and what they support. All commands
were run from `kit/` inside this member directory.

## 1. What I replayed

| command | result |
|---|---|
| `cd tools && python3 basics.py` | `U: mono triangles K16=0 K15=0`, `T: ...=0`; colour-degree vectors `(4,5,5),(5,4,5),(5,5,4)`; `nonred pairs 1218 sum q 6090 mean q 5.0`; nonred colour mean codegree `4.2326`; `Z29 control: degrees {15} triangles 0 max codegree 8 mean 5.0, alpha >= 29` |
| `cd packages/cap7 && python3 verify_diamond.py` | `A seven-pair must contain a diamond in its common set. Exact slack lower bound 499998375303/500000000000` |

So, replayed independently in this session: F1's arithmetic, the existence of
the two K15 templates and their colour-degree vectors, the Z29 control graph
(triangle-free, 15-regular, max codegree 8), and **C4 (the diamond: some
seven-pair carries four marks with five of six pairwise codegrees equal to 7)**.
I did not re-derive C4 by hand; I reproduced the package's certified replay of
its LP dual, which is a weaker (but independent) confirmation.

I did **not** replay C3, C5, C6, C7b, C9, or the 42-vertex SAT closures.

## 2. C4 as a dependency

The site lemma (`site_lemma.md`) uses no diamond input for its main inequality
(3.1): it holds for *any* four marks of a seven-pair with a common exterior
site. The diamond enters only in Corollary B.3, where five of the six pairs are
seven-paired and therefore $D = 7-q(c,d)$; with C4 replayed, B.3 applies to an
actually existing configuration.

Form of B.3 used downstream: a common exterior site of the four diamond marks
forces

$$q(c,d)+q(u,x)+q(v,x)\ \ge\ 18,\qquad
\sum_{\{s,s'\}\subseteq S}\bigl(7-q(s,s')\bigr)\ \le\ 3,$$

so in particular every common-site layout has the four marks *nearly* pairwise
seven-paired, and if $q(c,d)\le 3$ there is no common site at all.

## 3. C7 and C7b: an independent one-line re-derivation

Write $A_s=R(s)\setminus\{u,v\}$ for the four marks of a seven-pair that are red
to a site $x$, $S=R(x)\cap H$, $h=|S|=4$, $\alpha=q(u,x)-4$, $\beta=q(v,x)-4$,
and $z=\#\{y: y \text{ red to none of } u,v,x,\ y\notin\{u,v,x\},\ y \text{ red to no mark of } S\}$.
The site lemma's proof gives $A_s=\{x\}\cup(R(s)\cap N)$ with $|R(s)\cap N|=12$, hence

$$\Bigl|\bigcup_{s}A_s\Bigr| = 22+\alpha+\beta-z,\qquad
|R(x)\cap P| = 11-\alpha-\beta .$$

* $|R(x)\cap P|$ agrees identically with C7's
  $1+h+(7-q(u,x))+(7-q(v,x))$ (checked in `results/verify_site_lemma.py`, A7).
  C7's arithmetic is therefore confirmed independently.
* C7's conclusion $\bigl|\bigcup_s A_s\bigr|\le 28$ is exactly
  $\alpha+\beta\le 6$ here, i.e. it is *equivalent* to both centre codegrees
  being at most 7. Nothing is lost.
* **C7b's structural premise** ("if the union is 28 then all three centre pairs
  have $q=7$") becomes a one-line consequence: union $=28$ forces
  $\alpha+\beta=6$ and $z=0$, hence $q(u,x)=q(v,x)=7$. Conversely
  $\alpha+\beta=6$, $z=0$ gives union 28.

## 4. A caveat about the C7d census (not a claim of error)

The C7d entry in the handoff says: *"Every layout with a common site has union
28–31; 29–31 are impossible by C7, and all 147 layouts at 28 are refuted by
42-vertex proofs."*

The exact formula above shows that the red-only counts do **not** restrict a
common-site union to 28: with $z=0$ the union is $22+\alpha+\beta$, i.e.
$25,26,27,28$ for $\alpha+\beta=3,4,5,6$; and §5 of `site_lemma.md` exhibits a
fully consistent count-level structure with union $25$ and $\alpha+\beta=3$,
$D=0$ (all compatibility identities satisfied). Unions 29–31 are indeed
impossible.

So either the chart level excludes the $\alpha+\beta\le5$ common-site layouts,
or the census is not exhaustive. A general proof of C7d should cover
$|\bigcup A_s|\in\{25,26,27\}$ explicitly; the "28 only" restriction should not
be used as a lemma. This does not affect the 147 closed layouts at union 28,
which remain closed.
