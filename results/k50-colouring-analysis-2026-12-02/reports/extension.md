# Certified one-vertex extension barriers for the K50 archive

## Result

Let $\mathcal A$ be the set of 261 supplied strings, regarded as labelled
4-colourings of the edges of $K_{50}$ on vertices $0,\ldots,49$. For
$a\in\mathcal A$ and an integer $k\ge0$, define $\operatorname{Ext}_k(a)$ to
be the set of triangle-free-in-every-colour 4-colourings of $K_{51}$ on
vertices $0,\ldots,50$ which differ from $a$ on at most $k$ of the 1,225 old
edges. The 50 new edges incident with vertex 50 may be coloured arbitrarily.

**Theorem (complete archive census).**
$$\operatorname{Ext}_2(a)=\varnothing\qquad\text{for every }a\in\mathcal A.$$
Consequently, every labelled $K_{51}$ interior obtained from an archive
string by changing at most two old edges is non-extendable by one vertex. In
particular this includes ordinary extension with all old edges fixed and
extension after any single old-edge recolouring. Equivalently, the old-edge
Hamming distance from any archive string to the interior of any of its good
one-vertex extensions is at least 3.

This is a finite, labelled-neighbourhood statement, not a proof that no good
$K_{51}$ 4-colouring exists. It gives no parent closure and no change to
$51\le R_4(3)\le62$. No new $K_{51}$ object was found.

## Exact encoding and why UNSAT is equivalent

Index old edges lexicographically by $e=(i,j)$, $0\le i<j\le49$. For each old
edge and colour $c\in\{0,1,2,3\}$, introduce a Boolean $y_{e,c}$. For each old
vertex $v$ and colour $c$, introduce $x_{v,c}$, meaning that new edge $(v,50)$
has colour $c$. Each edge has exactly one colour (one at-least-one clause and
six pairwise at-most-one clauses per edge).

For every old triangle $i<j<h$ and every colour $c$, include
$$\neg y_{ij,c}\lor\neg y_{ih,c}\lor\neg y_{jh,c}.$$
For every old edge $ij$ and colour $c$, include
$$\neg y_{ij,c}\lor\neg x_{i,c}\lor\neg x_{j,c}.$$
The latter forbids precisely a monochromatic triangle $\{i,j,50\}$. No other
triangles exist in $K_{51}$.

If $a_e$ is the source colour of edge $e$, impose
$$\sum_{e}\sum_{c\ne a_e}y_{e,c}\le k.\tag{1}$$
Exactly-one-colour constraints make the left side of (1) exactly the Hamming
distance from $a$ on old edges. Thus a satisfying assignment is exactly a
member of $\operatorname{Ext}_k(a)$, and conversely every such extension gives
a satisfying assignment. The geometric part of the encoding is
only the clauses displayed above; (1) is encoded with PySAT's standard
sequential counter. Therefore an independently checked DRAT refutation proves
that the corresponding $\operatorname{Ext}_k(a)$ is empty.

For $k=0$ a separate simplified encoding was also used. It has only the 200
$x_{v,c}$ variables, exactly-one constraints at each old vertex, and, for each
source edge $ij$ whose old colour is $c$, the binary clause
$\neg x_{i,c}\lor\neg x_{j,c}$. These are exactly the fixed-old-edge extension
conditions.

## Completed computations and certificates

Source linkage and all statuses below were rechecked by
`consolidate_audit.py`; see `final-verification.json`.

| scope | variables / CNF clauses per file | solver outcomes | independently checked DRAT proofs | total proof bytes |
|---|---:|---:|---:|---:|
| fixed old edges ($k=0$) | 200 / 1,575 | 261 UNSAT | 261 VALID | 1,004,864 |
| at most 1 old-edge change | 8,774 / 103,246 | 261 UNSAT | 261 VALID | 422,673,167 |
| at most 2 old-edge changes | 12,446 / 110,588 | 261 UNSAT | 261 VALID | 1,841,340,141 |

There were **zero** SAT, UNKNOWN, or TIMEOUT outcomes. CaDiCaL 2.1.2 returned
UNSAT (exit 20) and wrote ASCII DRAT for every instance. `drat-trim` checked
all 783 CNF/proof pairs and printed `s VERIFIED`; its output and per-file SHA-256
receipts are in the three result directories. Moreover, all 261 fixed-edge
proofs passed `verify_drat.py`, a separate small implementation which checks
each addition by reverse unit propagation. That checker accepted 61,598 RUP
additions and 11,684 deletions, with every proof ending in the empty clause.

The `drat-trim` source used was
<https://github.com/marijnheule/drat-trim>, commit
`2e3b2dc0ecf938addbd779d42877b6ed69d9a985`; source SHA-256 is
`d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee`.
Provenance is also recorded in `.scratch/drat-trim/SOURCE`.

### Input-linked receipts

* Original ZIP SHA-256:
  `b611635bfb88fc55337e45ffe03450f0fda412b30beff704027542fa80b0e26d`.
* All 261 extracted text files match their `export/colorings/` ZIP entries
  byte for byte. They are 261 distinct valid 1,225-digit strings; the
  triangle-free premise was independently rechecked from decoded coordinates.
* Concatenating the raw files in increasing filename order and hashing gives
  `fee0c477ae96d3bf99cda874354e3694ac18a358b52c20c962cf4dc2105b7a8f`.
* Every `receipts.csv` contains exactly those 261 filenames in order and the
  individual source hash. Every CNF repeats its source filename/hash; the
  final audit compared these with the raw inputs and with the CNF/proof hashes
  in the checker receipts.

Ordered per-proof-set SHA-256 receipts (hash the concatenation of individual
proof hashes in filename order) are:

* $k=0$: `8970dbe45d5a3d6f3057a9ea7f01ff664ababfefae7a090691997dd006dc13e1`;
* $k=1$: `179a66523570a786716b1e277edb305d6364acee04f86fb7c1162bf2deeaf3cd`;
* $k=2$: `1745dee5837a8535cabc3071bdccb2052726a6724b71a2872a2cc56a987bf443`.

## Artifact map and replay

Scripts in this directory:

* `extension_audit.py` — validates each input, builds the fixed-edge CNFs,
  solves them, and writes proofs/receipts into `extension-results/`.
* `distance_audit.py` — direct full-triangle CNF for arbitrary old-edge
  Hamming radius; used at $k=1,2$ in `distance1-results/` and
  `distance2-results/`. Any SAT branch would be fully checked as a 1,275-digit
  good $K_{51}$ before a witness file was written.
* `verify_drat.py` — independent RUP checker used on all $k=0$ proofs.
* `verify_with_drat_trim.py` — batch certificate checker and hash receipts.
* `consolidate_audit.py` — source ZIP/extraction match, distinctness and
  triangle-free checks, complete filename/status comparison, CNF header and
  all CNF/proof hash comparison.
* `final-verification.json` — compact machine-readable final manifest.

From this directory, with the supplied input paths and compiled checker:

```bash
python3 consolidate_audit.py
python3 verify_drat.py extension-results
python3 verify_with_drat_trim.py extension-results
python3 verify_with_drat_trim.py distance1-results
python3 verify_with_drat_trim.py distance2-results
```

To regenerate rather than merely check the artifacts, run
`python3 extension_audit.py`, then
`python3 distance_audit.py --distance 1 --out distance1-results`, and
`python3 distance_audit.py --distance 2 --out distance2-results`, followed by
the verification commands above. The retained CNF/DRAT directories occupy
about 3.2 GB. Solver logs and both kinds of verification receipts are retained
beside the proofs.
