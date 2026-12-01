# U (14,7)+XT: not decided, but the known U (14,6) neighbourhood is closed off by certificates

**Verdict on the rung: undecided.** I found no model of exact plain `U (14,7)+XT`
and no refutation of it; I make no UNSAT claim about it. What I do have is a set of
exact, independently replayable statements that pin down how far the *only known*
`U (14,6)` model can be pushed, plus a complete (definition-level) proof that it
cannot be pushed by one word at all. Everything below is reproducible from
`tools/` in this directory.

## 1. The exact instance, reproduced

```
python3 tools/build_u7.py plain
  cnf/plain_U_14_7.cnf: N=21 vars=8993 clauses=33597
     6405  (1) cells + exactly five zeros
     2205  (2) ordinary-part independence
     2775  (3) per-arm coverage 4/5
    11130  (4) pair rule
     1197  (T) arm triangle-freeness
     2793  (XT) cross-arm triangle-freeness
     3507  (E5) intra-arm 4/5 split
     3585  (E6) column mixture with u = r
  sha256 b259eadb6fc8e41f970d68da1b847603d55fbfe16f701136c6ed255529f55897
```

`enc.build(U,[14,7],xt=True,extra=False)`, no pins, no sort, no optional family.
The hash equals m3's `full_U_14_7.cnf` **byte for byte**, and differs from the `T`
instance (`6b7cdcd6…`) — i.e. the two templates really are two instances over two
different 15-point colourings. Base + `E5` + `E6` only; no `E1..E4`, so this
instance is hereditary in `k` (see §5).

## 2. The U (14,6) witness has *no* single-word extension (complete, exact)

`tools/extend_one2.py wit/Uminus_14_6.json 6` — the B-arm (14 words) and the 6
`C'`-words of the verified witness are held fixed, and every word in the **full**
`W1 ∧ W2` domain is tried as the 7th short word:

| stage | count |
| --- | ---: |
| valid words (`W1` five 0s + `W2` template independence), U template | 254088 |
| + column-legal for a 7-word short arm (`C1`,`E6`: `f != 2` ≤ 5) | 254088 |
| + pair-compatible with every one of the 20 fixed words | 5674 |
| + exact pair stage on the 21 words (pair rule, `T`, `XT`) SAT | **0** |
| + `E5` consistent | 0 |

So all 5674 surviving candidates are refuted, each by an exact colouring search.
The word enumeration is independent of `enc.py` and reproduces m4's counts
(`U` 254088, `T` 254628). Control for the machinery: the same from-scratch checker
(`tools/audit_words.py`) reports **0 violations** on the coordinator's verified
`T (14,7)` model and on the `U (14,6)` witness.

Caveat recorded for honesty: a first version of this scan passed `sizes=[14,6]`
for a 21-word list and therefore never saw the candidate — it reported thousands of
"hits". The pinned-CNF check below caught it, the sizes were fixed, and the
corrected scan reports 0. The `n3 = 0` figure above is from the corrected run.

## 3. Pinning ladder on the exact CNF: 7 rungs, all `s VERIFIED`

Sub-instance: pin the first `npin` B-words of the witness at slots `0..npin-1`,
leave the remaining B slots **and all 7 short-arm slots free**, and lex-sort each
free block. Soundness: permuting slots inside one arm is an automorphism of every
plain family (cells, independence, coverage, pair rule, `T`, `XT`, `E5`, `E6` are all
slot-symmetric within an arm) and the pins touch no free slot, so a model of the
sorted instance exists iff a model with those pins exists. The encoding itself is
validated on a known model: the `k = 6` witness, short arm lex-sorted and pinned,
is SAT (`cnf/ctl_U_14_6_sortblock.cnf`, sha256 `0d2e6ad1…`, 0.0 s).

```
cadical -q -t <cap> --binary=false --checkproof=1 cnf/pin<N>_sort_<tag>.cnf out/pin<N>_<tag>.drat
drat-trim cnf/pin<N>_sort_<tag>.cnf out/pin<N>_<tag>.drat      ->  s VERIFIED
```

| npin | free slots | vars / clauses | cadical | cap | drat-trim | cnf sha256 (16) |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 14 | — | 9083 / 35331 | 5.8 s | 400 | 3.1 s | `a27238e35ddaf7f5` |
| 12 | 2 + 7 | 9098 / 35555 | 5.8 s | 120 | 5.3 s | `ffb5c95fb03e99cf` |
| 11 | 3 + 7 | 9113 / 35794 | 6.3 s | 120 | 4.7 s | `3bce442d72dc9b66` |
| 10 | 4 + 7 | 9128 / 36033 | 8.3 s | 120 | 8.1 s | `6688d896521993bf` |
| 9 | 5 + 7 | 9143 / 36272 | 11.9 s | 150 | 10.9 s | `6c2b6e47f083bf4d` |
| 8 | 6 + 7 | 9158 / 36511 | 121.4 s | 150 | 128.2 s | `fce2082365ded763` |
| **7** | **7 + 7** | **9173 / 36750** | **167.9 s** | **240** | **128.9 s** | **`3929f07f323a6441`** |

Full hashes in `log/certificates.txt`; replay transcripts in `log/drat_npin*.log`;
the `npin = 7` proof is 450 MB (`out/pin7_ladder3.drat`).

**Certified statement (npin = 7, the strongest).** No `U`-template two-arm
`(14,k)+XT` model with `k ≥ 7` has all of the seven words
`w0…w6` (the first seven B-words of m4's verified `U (14,6)` witness) among its
fourteen B-arm words.

*Proof of the reading.* Suppose a model has those 7 words in 7 distinct B slots;
arm-symmetry moves them to slots `0..6`, then lex-sorting the free blocks gives a
model of `cnf/pin7_sort_ladder3.cnf`, which is UNSAT (verified DRAT). Similarly a
`k > 7` model would, by heredity (§5), delete short words down to a `k = 7` model
with the same B-arm. `npin = 7` subsumes `npin = 8..14` because more pins is a
stronger restriction.

So every `U (14,7)` model must have a B-arm that **omits at least one of
`w0…w6`** (and, by the `npin = 14` rung, is not the witness's B-arm at all) — the
witness is locally rigid, and a positive answer needs a genuinely different B-arm,
not a repair of this one. This is *not* evidence of UNSAT and no such claim is made.

`npin = 6` was not attempted: cost grows steeply with every unpinned slot
(5.8, 5.8, 6.3, 8.3, 11.9, 121, 168 s — a 10× jump between `npin = 9` and 8), so the
next rung is the plausible place where my cap, not the instance, would decide.

## 4. Heredity, precisely

For the **plain** instance (base families + `E5` + `E6`, no `E1..E4`): if `X` is a
`(14,k)+XT` model then deleting any short-arm word gives a `(14,k-1)+XT` model.
Every family is per-word or per-pair, coverage sums over an arm (a 14-arm keeps its
4..5 profile, a shorter arm keeps its ≤ 5), and `E5`/`E6` are upper bounds.
Hence **SAT at `k` ⟹ SAT at every `k' ≤ k`**, and **UNSAT at `k` ⟹ UNSAT at every
`k'' ≥ k`** (contrapositive) — so a UNSAT `U (14,k)` at any `k ≥ 7` would close the
whole two-arm `U`-projection, and a SAT `U (14,7)` would settle every lower rung.
`E4` is the one non-hereditary family: it has a *lower* bound `k-5`, which is why it
may be added only while it is vacuous (`4 ≥ k-5`, i.e. `k ≤ 9` given full-B
coverage ≥ 4) — the baseline's point, confirmed here on all 14 witness files by
truncation (`tools/audit_e7.py` §"heredity": 0 failures on words).

## 5. E7 cross caps: sound as stated, and no witness violates them

`tools/audit_e7.py` (table in `log/audit_e7.log`): max cross count over
`c ∈ C', f ∈ {0,2,3}` and `b ∈ B, f ∈ {0,1,3}` is ≤ 5 on all 14 witnesses, and
**exactly 5** on the `T (14,7)` model, matching the coordinator's measurement; the
`U (14,6)` witness has max 4. Reason the family is *sound* (independently
re-derived): if 6 B-words all had cross colour `f ∈ {0,2,3}` to a fixed `c`, then
those 6 carry no `f`-coloured B-B edge, and B-B pairs avoid the B root colour 1, so
the `K6` is 2-coloured with `{0,2,3}\{f}`; `R(3,3)=6` gives a monochromatic triangle
in one of those two colours, which with `c` is a forbidden monochromatic triple.
Dually for the `b` rows with `{0,1,3}` (C'-C' pairs avoid the C' root colour 2). The
two colour sets in the statement are exactly the ones the argument covers — that is
why `f` is not more symmetric. E7 is therefore an implied constraint, safe to add;
the baseline measured that extras slow these instances down, so it is reported, not
recommended.

## 6. What is *not* established

* `U (14,7)+XT` itself: **open** in this direction. The full plain instance was not
  decided by any run here (the closest attempt, `npin = 6`, was not run at all).
* No UNSAT claim of any kind about a full (unpinned) template.
* The pair-stage refutations in §2 are Glucose decisions on a from-scratch
  encoding; they agree with the exact-CNF answer whenever both were computed
  (e.g. candidate word `323032233220000`: pair stage UNSAT, pinned CNF UNSAT), but
  only the §3 rungs have machine-checkable DRAT certificates.

## 7. Files

| path | what |
| --- | --- |
| `cnf/plain_U_14_7.cnf` | exact unpinned U (14,7) instance, sha256 `b259eadb…` |
| `cnf/pin7_sort_ladder3.cnf` | strongest sub-instance (7 pinned words, blocks sorted) |
| `out/pin7_ladder3.drat` | its 450 MB DRAT, replayed to `s VERIFIED` |
| `log/certificates.txt`, `log/drat_npin*.log` | hashes, timings, replay transcripts |
| `tools/deflib.py` | from-scratch words / pair stage (no `enc.py` code) |
| `tools/extend_one2.py` | the complete single-word extension scan (§2) |
| `tools/pinladder.py` | the pinning ladder (§3) |
| `tools/audit_words.py` | definition-level audit of any candidate (W1,W2,C1,E6,pair,T,XT,E5) |
| `tools/audit_e7.py` | E7 audit on all witnesses + heredity truncation check |
