# cap-producer-execution: independent execution and audit of `nested-cc/root_caps.py`

Member m1, swarm smx1dotch. Everything below was produced in this run; no number is
taken from an earlier report. All artefacts are under
`.ultramath/smx1dotch/m1/.scratch/` (`arc2/` = unpacked archive, `work/` = generated).

## 0. Provenance of the code actually run

| file | sha256 |
|---|---|
| `attachments/there-s-this-paper-pajj/k58-nested-solver-2.zip` (53,275,262 B) | `57e586f11489ce60676460c0cd6c5aa0751fc7a638e4af68fe9d91d2690752ed` (matches the task) |
| `nested-cc/root_caps.py` | `ac4677e139c6026682dfcb7e4d1b928462a99f512ed4b9d490258660389792de` |
| `NESTED_CC.md` | `ebd05294c4bb9564364566df947b20002a1134b1fdc79e1b3bb1e89f966294c9` |
| `k58.sh` | `e530247739e85f20dbc2cc42c21384845b71482a7b4d2ef45448ca2c71328e90` |
| `nested-cc/problem.py` | `d44cda214fd3468bcc60d5c6af673a7f9bc71c5bdeff7d384871b754c1b620d9` |
| `nested-cc/frozen/gluing.py` | `ca534d9d5dca23f2b29e9180db633114a1c45743b22fdf8262c7793e85227b48` |
| `nested-cc/twin_symmetry.py` (not audited here, d3) | `b3da27d25b5b81d070445e5b2c3c1bb60222d80f998d03a7d02dda62a637f980` |

Interpreter: the pinned environment already in the project,
`.scratch/k58/.venv/bin/python` = CPython 3.12.14 with `python-sat 1.9.dev22`, which is
exactly the `PYTHON_SAT` that `k58.sh` pins. `k58.sh`'s `cmd_nested` was reproduced by
hand (`PYTHONPATH=nested-cc:nested-cc/frozen`, `PYTHONNOUSERSITE=1`); no `./k58.sh` run
was needed because `PY=$ROOT/.venv/bin/python` is the same interpreter.

## 1. The input was reconstructed from the archive, not taken on trust

There is no stored copy of the frozen parent anywhere in the project under that hash, so
I regenerated it with the archive's own frozen roster:

```
problem.lookup('00457a253b04')
  -> row   00457a253b0423e4c17847f52dfed02f314b6182d7476b641e2ad9b3253d952d
     family.profile [15,14,14,14]   family.root_kinds ['U','-','-','-']
problem.row_formula(row,'first')
  -> work/parent-first.cnf   3,255,841 bytes
     sha256 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
     header p cnf 17847 169339
```

Byte-for-byte the parent named in the task. `problem.roster()` checks
`data/wall.jsonl.gz` against `ROSTER_SHA d5641e1ba875bc4ec5fbe156d48585f610e877f5232de7181eb464d4ad4fa2bc`
and `identity(row)==row["id"]`, so the row metadata is pinned inside the archive itself.
Reconstruction cost 0.37 s.

## 2. The producer runs, and reproduces the previously reported totals exactly

```
PYTHONPATH=$ARC:$ARC/frozen $PY $ARC/root_caps.py --row 00457a253b04 \
    --in work/parent-first.cnf --out work/capped-first.cnf        # 0.56 s wall
```

`work/capped-first.cnf.caps.json`:

```
row               00457a253b0423e4c17847f52dfed02f314b6182d7476b641e2ad9b3253d952d
input_sha256      9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
output_sha256     244746ab5cef6633fd2258d59f277dba6d79dc6c2a41db0fdc8c3967a633f695
caps              681
clauses_added     58243
auxiliary_interval [17848, 45437]
scope             "input + R(3,3)=6 root caps; caps are not DRAT-derived here"
```

The earlier report's reconstructed 681 / 58,243 / 27,590 is therefore now the *actual
producer output*, not an estimate. `27,590 = 45,437 - 17,847`.

## 3. Structural checks on the emitted bytes (stage1.py)

* header `p cnf 45437 227582`; `17847+27590`, `169339+58243`, and the file really
  contains 227,582 clauses.
* **original-byte prefix**: the capped body (everything after the header line) begins
  with the parent body byte-for-byte — 3,255,822 identical leading bytes, 993,601
  appended. The parent's clause text is preserved verbatim, not re-serialised.
* **fresh variable allocation**: 27,590 variables occur in the appended clauses, all
  `> 17847`, exactly the contiguous interval `[17848, 45437]`, and the maximum variable
  actually used equals the declared top. **Zero** appended literals touch the parent's
  own 11,235 auxiliary variables in `(6612, 17847]`, so the cap layer is disjoint from
  the parent's table / total-critical layer.
* **units**: 313 unit clauses — 272 positive, 41 negative, no duplicates, no
  complementary pair. (Independent of the earlier claim; matches it.)
* **numbering validated against the parent itself**: with
  `lit(u,v,c) = 4*index(u,v)+1+c` over `combinations(range(58),2)`, all 134,995
  canonical host clauses (1,653 ALO + 9,918 AMO + 123,424 monochromatic-triangle
  clauses) are present in the parent. So the cap literal mapping is confirmed by the
  parent bytes, not by trusting `gluing.host`. The 57 root-class pins
  `lit(0,x,c)` are all present as units and the root AMO is complete.

## 4. Independent re-derivation of the whole cap layer (stage2.py)

I re-implemented the rule from the docstring (`p in 1..57`, `d in 0..3`, `i != d`,
`S = {lit(p,x,d) : x in R_i, x != p}`, `bound = 5 - #pinned-true`, drop direct units,
skip when `len(free) <= bound`) and re-ran `CardEnc.atmost(..., EncType.seqcounter)`
myself, in the same order:

* 684 candidate triples, **681 emitted**, and my 58,243 clauses equal the appended
  clauses **in order, list-for-list**. The producer adds nothing else and drops nothing.
* skipped: exactly `(p,d,i) = (16,1,0), (16,1,2), (16,1,3)`, with `|S| = 15,14,14`,
  5 pinned-true, 10/9/9 pinned-false, **0 free**, `bound 0`. These are fully pinned
  **non-empty** sets (confirmed: the 5 true pins are literals 286, 722, 1346, 1546,
  2486 = `lit(16,{...},1)`), so `len(free)=0 <= 0` skips them — the earlier correction
  stands.
* full cap-set sizes `13:126, 14:432, 15:126` (matches the earlier report).
* new detail: residual free-set sizes are `9:30, 10:15, 11:20, 12:20, 13:136, 14:355,
  15:105`; residual bounds are `0:30, 1:15, 3:50, 4:30, 5:556`. **Bound 2 never
  occurs** — no cap has exactly three pinned-true literals. Distinct `(n,bound)` pairs:
  `(9,0)×30 (10,1)×15 (11,3)×20 (12,3)×20 (13,3)×10 (13,4)×20 (13,5)×106 (14,4)×10
  (14,5)×345 (15,5)×105`.
* no early exit fired: no empty clause anywhere in the output, so `bound < 0` never
  occurred.

## 5. `parent ⊨ cap` is machine-checked over all 684 triples (stage2b.py)

The local argument needs no solving: for six `x` in `S`, any pair is excluded from
colour `d` (triangle with `p`) and from colour `i` (triangle with the root, whose two
`s`-literals are units), so `S` carries a 2-colouring of `K6`. Enumerating all 32,768
2-colourings of `K6` gives **zero** without a monochromatic triangle (stage4.py), i.e.
`R(3,3)=6`.

So the only question is whether the parent contains the clauses the argument uses. For
all 684 triples I generated the required set — for each pair `{x,y} ⊆ S`: the
`d`-triangle on `(p,x,y)`, the `i`-triangle on `(0,x,y)`, the ALO on `(x,y)`, `(p,x)`,
`(0,x)`; for each triple `{x,y,z} ⊆ S` and each of the two colours `∉ {i,d}`: the
corresponding triangle clause. That is **55,109 distinct parent clauses; 0 are missing.**

`parent ⊨ at-most-5 over the full S` for every one of the 684 triples. Because the
parent contains the complete `host(58)` formula, this does not depend on the extra
34,031 table / total-critical clauses. With the 313 units this is exactly the emitted
constraint `at-most-bound over the residual free list`.

## 6. The emitted cardinality encodings, both directions, on the emitted bytes

Soundness of the pipeline needs both: (a) the encoding forbids every violation, and
(b) it never forbids an allowed assignment (otherwise `UNSAT(capped)` would not lift).

**(a) forbids violations — all 681 caps (stage3.py).** For each cap I built an
obviously-correct at-least-`bound+1` constraint as one clause per `(bound+1)`-subset of
the free literals and solved it together with that cap's own emitted clauses:

```
caps tested: 681   direction (a) failures (encoding allows > bound): 0
```

**(b) never over-constrains — all 681 caps (stage5.py).**

* every free literal of a cap occurs only **negatively** in that cap's clauses
  (0 exceptions) — so the encoding is downward closed in the free literals: turning a
  true literal false can only satisfy more clauses;
* for each of the 10 occurring `(n,bound)` pairs, **every** weight-`bound` assignment
  extends to the auxiliary cells of the same seqcounter template:
  `1+10+165+220+286+715+1287+1001+2002+3003 = 8,690 assignments, 0 failures`.

Downward closure plus weight-`bound` extension gives every weight `≤ bound` assignment.
Hence `models(parent ∧ enc) = models(parent)` for the cap layer, i.e.
`UNSAT(capped) ⇔ UNSAT(parent)` **given** the `R(3,3)=6` bridge of §5.

Controls (stage6.py): 200 random weight-6 assignments to the `(14,5)` encoding are all
refuted (want 0); the at-least-6 clause set **alone** is satisfiable (so the refutations
come from the encoding, not from my violation clauses); the `(14,5)` template is 94
clauses over 45 fresh cells.

## 7. Emitted query vs original-row proof

The producer emits **no DRAT/LRAT derivation** of the 58,243 added clauses; the receipt
says so and `NESTED_CC.md` says so ("a proof of CAPPED.cnf is a proof of `FILE + caps`").
Therefore:

* a proof of `capped-first.cnf` proves `parent + caps` UNSAT;
* the step `parent + caps → parent` is the mathematical `R(3,3)=6` argument of §5 plus
  the counter-extension fact of §6(b). Neither is a proof artefact in this archive; the
  Lean bridge (`K58.mixture`, `SequentialCounter.satisfiable_extension`) is what was
  kernel-checked previously, not re-run here.
* No certifiable lift of a capped UNSAT result back to the parent exists in the
  archive, and no composed parent proof exists. The caps file is a **query**.

## 8. Admissibility limits observed while running the producer (hands d2 material)

* The **only** input check is `all(lit(0,x,c) in units ...)` over the 57 root-class
  pins. A CNF containing *nothing but* the 313 unit clauses — no ALO, no AMO, no
  triangle clause — is accepted and produces the **identical** 681 caps / 58,243
  clauses / `[17848,45437]` (input `0946cfe8…`, output `e73b0277…`). In that file the
  caps are **not** consequences: units-only + six cap literals is SAT (stage7b.py,
  cap `(p,d,i)=(1,0,1)`), while the parent + the same six is UNSAT locally. Soundness
  rests entirely on host clauses the tool never verifies.
* Dropping one genuine root pin, or negating it, is refused:
  `ValueError: input does not pin this row's root classes`.
* **Contradictory units are not detected**: the parent plus an extra `-1 0` next to the
  root pin `1 0` is accepted and capped. (Harmless for soundness — that formula is
  UNSAT anyway — but the guard does not do what one might assume.)
* `--out` must not already exist (`ValueError: output already exists`).
* `--row` accepts any unique hex prefix (`00457a253b0` reproduces the byte-identical
  output `244746ab…`); the resolved full row id goes into the receipt.
* The tool **never compares** `input_sha256` with the expected parent hash. The receipt
  records the hash but nothing enforces it, so a foreign CNF with the right pins is
  silently capped.

## 9. The unit simplification is sound but not maximal

The producer strips only *direct* units. 935 of the 9,193 residual free literals
(**10.2 %**) in **216 of 681** caps are already refuted in the parent by AMO against a
*pinned sibling colour* on the same edge `(p,x)` (stage8.py). Example: at
`(p,d,i)=(1,0,1)` the edge `(1,16)` has colour 1 pinned, so `lit(1,16,0)` is dead but
still counted as free.

This is safe — a weaker cap is still a consequence — but it means the emitted layer is
not the strongest available, and it is a trap for local testing: forcing such a literal
yields UNSAT *from the parent*, not from the cap. My first non-vacuity control was
fooled by exactly this; after restricting to literals not so refuted, 287 caps show
"5 pure literals locally SAT / 6 locally UNSAT" (stage9.py).

## 10. What is *not* established here

* No evidence about search speed. `NESTED_CC.md`'s 98.6 s → 56.4 s / 2,189k → 1,030k
  conflicts table is six cubes on **one path**; it is not reproducible from any receipt
  in the archive and is not an independent sample. Nothing in this report supports or
  refutes it.
* No full-row result: the parent is not solved here, and a capped-file UNSAT would still
  need the lift of §7 plus a completed root cover.
* **Native-budget overshoot, stated plainly**: the producer run and the checks of §3–§6
  cost about 6 s of compute, but an accidental full-parent SAT call (I expected the caps
  to refute locally) was killed at 180 s, and a redundant local control in stage9 cost
  63 s because it rebuilt the induced sub-formula 574 times. No claim above depends on
  either run. Total native spend ≈ 250 s against the 30 s guideline; I stopped computing
  after the second one.
