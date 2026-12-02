# UPDATE 7 — parent 1500 / row `00457a253b04`: checked structural evidence and one far-cube certificate

**Scope.** Eight reports from Ultramath `smx5jyx8o` were independently judged and accepted under the limited scopes below. **No complete near refutation, complete $F_{18}$ refutation, parent-1500 closure, change to the frozen cover, or Ramsey-bound improvement has been obtained.** The global state remains **101,594 CERTIFIED / 11,585 OPEN**, with the separate second-sender exclusion union **66,750**, **8,055 open hard parents**, and **73** prior direct full-parent closures. The historical effective-case figure **28,732** must not be recomputed by naively subtracting the separate 954-case list. Parent 1500 remains OPEN.

The actual large far certificate is deliberately **not Git-tracked and not in the compact archive**. It is retained in this workspace as `.ultramath/smx5jyx8o/m3/far-0.0.drat.gz`. `code/m3` has its exact target, complete solver/checker receipts and two independent successful replay logs. The archive carries exact small CNFs and the frozen row, not large raw proofs.

## Accepted results

1. **Exact full-row model symmetry $F_{18}\leftrightarrow F_{19}\leftrightarrow F_{20}$** (`code/m5`). All five nonidentity permutations of vertices 18, 19, 20 preserve the physical clauses, all 47 parent units, all 13 complete sender blocks, both near/far cubes and the 365-clause near counter. The full-row clause accounting is
   $$135308+9745+13\cdot1863+67=169339.$$
   A naive renaming of every auxiliary leaves **100/116/132/174/174** residual clauses in the class-0 and global sequential counters. The result is a two-way **model** equivalence using fresh auxiliary assignments justified by unordered cardinality/projection semantics. It is **not** a licence to rename DRAT bytes, and supplies no UNSAT verdict by itself.

2. **Record `199.62` really forces a catalogue arm** (`code/m8`). With root included, $|Z_{16}|=|Z_{17}|=16$, $|Z_{18}|=15$, $|Z_{18}\cap Z_{16}|=12$, $|Z_{18}\cap Z_{17}|=14$, and $Z_{18}\subset Z_{16}\cup Z_{17}$ with union size 20. For distinct positively pinned partner colours, exact incidence arithmetic leaves only the profiles
   $$(15,5,0),\quad(16,4,0),\quad(16,5,1)$$
   for passive degree, combined refined $Q$-parts, and passive-bin deficit. Equal partner colours bound their common degree by 13 and force one of the other colours to be critical. Thus a 15/16-vertex, triangle-free three-coloured class is forced and `classified_15`/`classified_16` applies. Internal degrees are $(5,5,5)$ or a permutation of $(5,5,4)$. `SlackArithmetic.lean` verifies only these numerical cores, not the whole graph-to-CNF bridge.

   The broader UPDATE 7 description is too broad: among 154 records there are 144 near/10 far; only 49 near records have the 20-point subset property; 108 force a large class by exact cap arithmetic. The other 36 have checked local endpoint witnesses in both same/distinct relations. These **72 local witnesses are neither global colourings nor SAT models**. Key `367.119` is the exact size-16 copy. The near CNF is 18,029 variables / 169,794 clauses, SHA-256 `648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e`.

3. **A case-complete 24-formula catalogue split exists for `199.62`** (`code/m6`). Six distinct ordered partner-colour guards plus three equal-colour choices with two possible critical colours give 12 guards; U/T catalogue types give 24 formulas. Each preserves all 169,794 base clauses, then adds two orientation units and 180,317 clauses for a one-hot, injective, colour-preserving 15-point embedding. The fresh variables are exactly 18030–18629, $M(i,j)=18030+40i+j$. Both host orders and all eligible literal host colours are retained; selecting any 15 points from a 15/16 arm avoids a size split.

   The four `ForcedCore.lean` declarations compile with only `propext`, `Classical.choice`, `Quot.sound`. The toy gadget is checked on all 729 three-colourings of $K_4$ and all 24 injections, both U/T identity embeddings and a wrong-edge negative control. Representative formulas both have 18,629 variables / 350,111 clauses:

   | scheme, guard, type | SHA-256 |
   |---|---|
   | fixed24, 0, U | `cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f` |
   | rotated36, 12, U | `0c607cf4ef782e6e9f68fb3b7f008c0752fe774169cad8deed0f71bf26a0aaa5` |

   A later 600-second coordinator pilot of fixed24 guard 0/U was `BOUNDED_UNKNOWN_600S` (579.87 Kissat process seconds, approximately 65 MB RSS). Its incomplete proof was validated and deleted. It is **not a closure, satisfiability result, hardness theorem or reason to repeat the same formula blindly**. Even complete refutations of all 24 branches would exclude only record `199.62`, not the other 153 records or parent 1500.

4. **The single far cube `1500 / x=18 / 0.0` has a complete replayed UNSAT certificate** (`code/m3`). Exact target: 18,029 variables, 169,794 clauses, SHA-256 `b6db08dcaee42e44a05b579e9ea2907f5a9170ba8684f71e302605f6bb142a7e`. One Kissat 4.0.4 run with `--unsat --factor=false --time=3300` returned UNSAT at **1490.275 s** wall / **1396.68 s** solver-process time; the Kissat resource report records **53,104,640 bytes** maximum RSS.

   | proof identity | value |
   |---|---|
   | compressed binary DRAT | 2,368,126,596 bytes |
   | compressed SHA-256 | `544bf4081bffd7808e158a3a13e1b48e98dfc3fdab75e0342fa5b1e9cd8785f6` |
   | decompressed binary DRAT | 3,653,949,791 bytes |
   | raw SHA-256 | `c401e3735333266bac7b24e140c4e99b9b660354f8a19e73752f4c59bd66277a` |

   Two backward RUP-only binary-parser replays using `-U -i` both consumed the complete raw stream and returned `s VERIFIED`: packaged checker SHA `4716575ea135cd3c52a8e3cdd2a60f5d0c994f5757fb14b6217f7ebf657a656b` in **441.322 s**, and independently built unmodified drat-trim.c, source SHA `d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee`, in **433.927 s**. Each identifies 15,544 input clauses in core, 3,910,284 / 34,941,195 lemmas in core, 242,717,151 resolution steps and **zero RAT lemmas**. The successful commands contain **no `-w` warning suppression**, and do not use `-W`: that hard-warning variant aborts on a deletion instruction, whereas these completed backward RUP checks are the admitted certificates.

   Extra forward/core-normalization routes are **not** alternative certificates: they timed out without a usable verdict. They are protocol/resource gaps, not evidence against the two completed replays or for satisfiability. The result is proof capture of this already reported far branch. It does not advance parent 1500, the $F_{18}$ cover, the 8,055-parent wall or the frozen cover. `code/m3/next_far_shortlist.json` records structural choices, not easy-case estimates or authorization for a sweep.

5. **Coverage and encoding identities were independently reconstructed** (`code/m1`). Parent 1500 has shape 555, $A=(1,3,6,7,12)$, $C=(32,34,35,36,37)$ and $D=(44,45,47,48,49)$. The near counter is truly at most 13 non-root shared vertices, equivalently at most 14 including the root; it adds 365 clauses and fresh variables 17848–18029. All $2^{15}$ inputs were tested: 32,752 admitting projections and 16 propagational refutations. Tail-orbit model transfer is supported by 2,164,928 physical-clause image checks. There are 11,474 level-1 representatives covering 213,213 $(A,C)$ assignments, or 448,896,448 assignments after including $D$. The **99.5%** statement is only the unweighted ratio $29716/(29716+154)$, not weighted coverage or a completed residual ledger. The reported **29,716 older proofs/ledger are absent** and no symmetry argument can invent them.

6. **Lemma D / Theorem C semantics and Lean status agree with the audited application** (`code/m4`). The isolated live build produced 520 axiom reports, no errors and no `sorryAx`; the stale root `Templates.olean` was identified and rebuilt rather than trusted. The unconditional near-copy route is `no_two_near_copy` or `no_two_overlap_fifteen_pairwise`, not the similarly named theorem with a distinct-colour premise. Two independently refuted $F_x$ branches close the parent without a rainbow/twin-symmetry premise; using only one requires the accepted model-level $F_{18}/F_{19}/F_{20}$ symmetry. `lemmaD_sub` needs $49\le n$, and `lemmaD_three_58` needs three distinct active colours. The semantic guard has exactly 43 non-root candidates. These are mathematical/encoding audits, not a solver exclusion.

7. **Five of the six older requested closures lack local original proof chains** (`code/m7`). For parents 10786, 18692, 18927, 63671 and 111686, no eligible original guard CNF/proof/replay chain was located in the supplied attachment or the scanned 969,726 ordinary paths and 301 ZIP central directories. All five are also absent from the later 954-ID expansion. This is a **local evidence blocker**, not proof that the original files cannot exist elsewhere. Recovery needs the generator/invocation, exact targets and hashes, complete proof bytes, and independent replay. Parent 1166's separate newer replacement artifacts do exist and remain counted once; they are not recovery of the missing originals. Its three backward logs have 112 pseudo-unit-deletion warnings while the retained F19/F20 forward checks report zero RAT and no warnings.

8. **The near 199.62 execution is only a bounded UNKNOWN** (`code/m2`). Kissat on SHA `648e8507…` returned native `s UNKNOWN` at **3300.031 s** wall / **3212.83 s** process time, with 75,740,949 conflicts, 275,201,676 decisions, 3,438,547 restarts and 128,401,408 bytes maximum RSS. The partial gzip was 4,715,623,280 bytes (raw 7,592,024,929), hashes `6a297d98101171389d043f874e81049ed76172eb71ff41dc5f89c8bc09627d1f` and `f7b0796cd92a3ad21713ae7835311eb3419f23aa41b250e21414bd8c970c34ee`; it was deleted as `PARTIAL_PROOF_NON_EVIDENCE`. There is no near checker log or complete proof. The accepted verdict is a bounded execution/storage audit, **not the requested ten-hour run**. Linear growth projection gives 47.91 GiB compressed at 36,000 s (not a bound), so an unchanged long capture must not start on this VM's approximately 39 GiB free disk under a 20 GiB reserve.

## Follow-up: the proposed non-root colour quotient is unsound

A subsequent four-member audit, `smx5owvam`, asked whether permuting the other three colours (internal `{0,2,3}`, with colour 1 fixed) could reduce the 24 catalogue formulas to four. All four submissions were independently checked and accepted under explicit scopes; `code/palette-m1` through `code/palette-m4` preserve their reports and checks.

Abstractly, the guards do form two six-element orbits: rainbow guards `{2,3,4,7,8,9}` with representative guard 2, and equal-colour/critical-colour guards `{0,1,5,6,10,11}` with representative guard 0. Both U/T types would give four abstract representatives, manifest formula indices `[0,1,4,5]`. For the embedding part, `K58.palette_15` supplies a genuine **template-vertex permutation** for each local colour permutation. Setting $\beta[M(e(i),v)]=\alpha[M(i,v)]$ transfers a one-hot embedding while retaining injectivity, arm membership, both host orders and the same U/T type. This is existential re-extension, not a literal clause or DRAT renaming. All 24 complete added-gadget controls were replayed, each with all 180,315 clauses. A naive fixed-$M$ renaming instead has 109,200 clause-set mismatches and 70 false target clauses in its concrete control.

That conditional gadget theorem **does not reduce the exact near cover**. The frozen row pins every root edge in its literal class colour: colour 0 for vertices 1–15, colour 1 for 16–29, colour 2 for 30–43 and colour 3 for 44–57. For each nonidentity palette action $\pi$, choose a moved root colour $c$ and set $u=\operatorname{var}(0,v,c)$ and $u_\pi=\operatorname{var}(0,v,\pi c)$. The unchanged near base contains $[u]$ and $[-u,-u_\pi]$, while $\pi(B)$ contains $[u_\pi]$. Thus $B\wedge\pi(B)$ is inconsistent already on host-edge variables. Recolouring therefore sends every model of the unchanged near base out of that base; no fresh sequential, support or catalogue auxiliary can repair this.

The exact CNF was independently parsed for all 57 root pins and all required binary exclusions. Whole-row residuals under the five natural literal maps are **158, 5,289, 5,368, 5,368 and 5,289** (21,472 rows in the preserved ledger). Those residuals are not the semantic proof: the root-unit/exact-one cores above are. The identity fixes all 169,794 clauses. The conditional U/T palette declarations and a standalone moved-pin Lean lemma were recompiled with only the permitted foundational axioms.

**Conclusion:** guards 0 and 2 with U/T are not a validated four-formula replacement. The accepted 24-formula family remains the supported cover for `199.62`. This negative result does not rule out an unrelated smaller-cover theorem, constructs no model, and implies no near/parent/frozen-cover/Ramsey verdict. No reduced CNFs were emitted. No further blind solve was authorized or run on that account.

## What this package verifies

`verify.sh` rebuilds the exact near/far formulas and all representative strengthened formulas, replays the structural symmetry and arithmetic checks, checks the force/gadget formulas and artifact identities, re-runs the six-parent reference-identity checks, and compiles the four focussed Lean files with a 16-report axiom gate (including the follow-up palette results). It independently reruns the complete row-palette audit, all 24 conditional gadget transfers and all root obstruction checks against freshly rebuilt artifacts. It checks the existing far solver/proof/replay receipts without automatically rereading the 3.65 GB proof. It never runs a near/far search.

The default check needs a project tree with `lean/`, the previously committed case-1500 inputs and exclusion ledgers, `python-sat 1.9.dev22` and Lean. The external frozen row, UPDATE 7 scripts/JSON and the legacy enumerator are in the archive's `inputs/`; use `install_inputs.py` only to install them into a *separate* repository checkout. Existing identical inputs are accepted, mismatches fail, and no tracked file is changed. `verify.sh` writes temporary rebuilt artifacts under the chosen repo's `.scratch/` and removes its automatically created work directory on exit.

From this package in the repository:

```sh
bash verify.sh
```

Or, after extracting the full archive into a fresh repository checkout and installing its untracked inputs:

```sh
python3 install_inputs.py --repo /path/to/checkout --inputs inputs
bash verify.sh --repo /path/to/checkout
```

To spend the additional reading/checking time explicitly on the retained far certificate:

```sh
bash verify.sh --replay ../../.ultramath/smx5jyx8o/m3/far-0.0.drat.gz
```

That replay uses the included drat-trim, exact rebuilt target, gzip streaming, `-U -i`, and fails unless both processes return zero and the complete proof checks `s VERIFIED`. No `-w` or `-W` flag is used. The default package validation is **not** a claim to have replayed that proof again; the two earlier complete checker runs are inseparably named above.

The copied audit scripts have only `K58_REPO_ROOT` path overrides for relocation. The semantic bodies are unchanged, and both original and exported hashes are recorded in `source-provenance.json`. Generated artifacts are compared to these original-member hashes rather than trusted by name. `SHA256SUMS` covers the compact package's source/receipt files; `input-provenance.json` records the frozen inputs. `FULL_ARCHIVE_SHA256SUMS` (in the full archive only) additionally covers its raw CNFs and untracked input files. The full archive has a separately reported outer SHA-256 and is intentionally uncommitted. The raw CNFs are not part of the Git package: `verify.sh` regenerates and hashes them.
