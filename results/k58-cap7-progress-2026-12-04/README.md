# Cap-seven: corrected site bound and four-colour cell counts

## Scope

**Retraction of the first version (user correction).** The earlier version of
this package claimed that C7d had been proved directly. That claim was wrong.
The valid bound is **at most one** exterior common site, not zero. A singleton
common site produces a red $K_{4,3}$, which is allowed. The 147 special-layout
computations and the general C7d problem remain necessary and open.

### 1. What survives: at most one common exterior site

Let the red graph be triangle-free, 15-regular on 58 vertices, and have all
nonedge codegrees at most seven. Let $u,v$ have common red neighbourhood $H$.
For four distinct marks $m_i\in H$, put $A_i=R(m_i)\setminus\{u,v\}$. If $x$ is
a common exterior site, then $u,v,x$ belong to all four $R(m_i)$. A fourth common
neighbour $y$ would produce a red $K_{4,4}$ on the marks and $\{u,v,x,y\}$.

Under cap-7 such a $K_{4,4}$ cannot exist: its two neighbourhood unions are
disjoint and each has at least 30 vertices, by the residual-pair bound
$$4+4(15-4)-6(7-4)=30.$$
This uses $15-4=11$ residual neighbours per side vertex and at most $7-4=3$ per
residual pair intersection. Hence the common red neighbourhood is exactly
$\{u,v,x\}$, and there cannot be two exterior common sites:
$$\left|\bigcap_i A_i\right|\le 1.$$

**This is not a placement exclusion and not a general proof of C7d.** The single
singleton case is compatible with a red $K_{4,3}$. The old claims that this
eliminates C7b/c, the common-site branch, or the 147 size-28 proofs are
retracted. See `COMMON_SITE_LEMMA.md`, now marked explicitly as retracted.

### 2. Exact four-colour cell and triangle identities (independently replayed)

For the four-colour uniform branch, nonred colours $0,1,2$ and red colour 3:

* Every red edge has a $(4,5,5)$ split into the three nonred neighbourhoods at
  either end. At every vertex exactly five red edges of each defect colour occur.
* The three other-colour cells inside a nonred colour-neighbourhood sum to 13,
  so they have profile $(5,5,3)$ or $(5,4,4)$.
* Using both K15 templates, $\tau(3,3;j)=2030$, $V+2A=5278$, and there are
  exactly 8932 rainbow triangles. Here $V$ counts two-nonred-edge/one-red-edge
  triangles and $A$ counts triangles with exactly three nonred colours.
* $1218\le V\le2030$. The identity in degrees is a direct ordered-double-count;
  these are not new refutations of cap-7.

`work/four_colour_cells.md` holds the proof. `work/verify_cells.py` was replayed:
its templates and exhaustive K5 checks passed. The report isolates defect-colour
symmetry as an **open conjecture**, not a proved lemma. Its aggregate consistency
remarks cover the explicit local/global bounds examined there; they must not be
read as showing that every conceivable LP/SDP approach is ineffective.

## Reproduction

```sh
python3 results/k58-cap7-progress-2026-12-04/work/unique_common_site.py
python3 results/k58-cap7-progress-2026-12-04/work/verify_cells.py
```

Only Python's standard library is required. The numerical scripts are control
checks for the verified combinatorial arguments, not a substitute for them; no
large solver or layout search was needed. Cap-7 as a whole remains open.
