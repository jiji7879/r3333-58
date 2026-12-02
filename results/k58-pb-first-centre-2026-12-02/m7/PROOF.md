# m7 result: verified shared-role compression, one OPEN proof-producing pilot

## 1. Outcome and scope

The m7 work establishes a **64.5542% smaller, projection-equivalent version of the complete attached six-witness case encoder** and measures one fresh representative instance. The exact new instance has 162,303 variables and 1,411,244 clauses instead of the attached arithmetic totals 164,277 and 3,981,416. It preserves the attached physical base, cardinalities, case pins, and all six witness requirements at centres 2..7.

The single approved CaDiCaL/DRAT pilot on fresh `U / (U,palette 0,root position 1)` returned **OPEN after 600 s**. It is not UNSAT and closes no case. No solver-time improvement is established. The 144/24-case split, the `(15,14,14,14)` wall, and the actual status of `R(3,3,3,3)` are unchanged. No second K58 solve or old-sample baseline was launched by m7.

## 2. Exact physical base

The three supplied files were read directly. Their Python-sat runners construct no proof stream and record statuses, not replayable certificates. The new build uses the attached `pb58c.build(...,nwit=0)` physical base unchanged. For the reference `U/(U,0,0)`, that base is exactly:

- 158,445 variables through the attached sequential counters;
- 445,646 clauses;
- canonical DIMACS SHA256 `d67c7f23cc081ddfb6e1eb8f2d1f4a118a7d05058c37b27e9ee5b37d6edcfee1`.

The candidate adds witnesses only after this base. Its 42 red/non-red centre-link pins, 91 internal link colours, root/cell colours, `hi=15` red and `hi=14` non-red degree caps, and all support marginals are inherited rather than recreated or weakened. No parent-1500 assumption or m4 extra counter is included in the pilot CNF.

## 3. Shared-role witness construction and model equivalence

The complete proof is in `shared_role_audit.md`. The key steps are:

1. Any original `(kind,palette,placement)` can be relabelled locally to identity palette and one of twelve root representatives, U `{0,1,2}` and T `{0,1,2,4,5,6,7,9,12}`. If `q` realizes the palette and `h` is a colour-preserving automorphism normalizing the root, the new placement is `N[h(q(i))]=P[i]`. Host 0, the red support, and every physical edge are unchanged.
2. Each witness uses twelve one-hot normalized-state selectors, one U-kind flag, and `42*15` shared outside-host role variables. This is **643 auxiliary variables**, not the attached 972 and not a per-branch duplication. Host 0 is represented by the selected root role, with root-occupancy clauses excluding outside hosts at that role.
3. Both red incidence directions and both injectivity directions are retained. Position coverage includes root-selector literals exactly where host 0 can occupy a role.
4. Root-support clauses force each active host role into the cell prescribed by the selected root/template relation and the existing physical root-cell pin.
5. For each role pair, the encoder retains the finite union of all normalized-state cell domains and required incidence literals. Root support rules out every domain unavailable to the selected state; the kind flag disambiguates domains where U and T require different colours. Thus union gluing does not drop any real embedding and adds no physical restriction.

Old-to-new: normalize the placement as above and assign its shared roles. New-to-old: decode the unique selected normalized state and reconstruct the attached identity-palette selector and placement. These give satisfying valuations in both directions, independently for each centre; other witnesses and the physical valuation are untouched.

The exact per-witness count is

```
 selector/kind                    79
 red incidence + host injectivity 5,082
 position coverage                 15
 position at-most-one          12,915
 root occupancy                   504
 root support                     504
 union gluing                 141,834
 total                        160,933 clauses / 643 variables
```

Consequently six witnesses add 965,598 clauses and 3,858 variables to the unchanged base:

```
 attached: 164,277 vars / 3,981,416 clauses
 new:      162,303 vars / 1,411,244 clauses
 change:    -1,974 vars / -2,570,172 clauses = -64.5542%
```

This is an auxiliary encoding change, not a monotonic weakening or a restricted second-level branch.

## 4. Independent controls and target identity

Semantic and identity evidence was produced separately from the solver:

- m2's `root_shared_control_receipt.json` checked all 180 old fixed parameter branches forward and all 12 normalized states backward, including wrong-colour, wrong-host-arm, and wrong-root controls.
- m6's independent `receipts/shared-acceptance.json` passed the same full 180-to-12 and 12-to-original satisfying-valuation coverage; it reports zero surviving embeddings for the deliberate non-red flip over all 180 old specifications and rejection of the wrong-arm/root controls. It used 11.33 process-CPU seconds and no solver.
- m7 independently implemented `reconstruct_shared.py` and separately derived the proof/counts in `shared_role_audit.md`. It reproduced m2's full reference `U/(U,0,0)` CNF exactly: SHA256 `f8242345018ddc1786c90a1da13514055c6637d49593221be0288540631114db`.
- m6 independently regenerated the actual fresh target, compared all 1,411,244 clauses, confirmed ordered base-prefix identity, and obtained the identical target SHA. See its `receipts/shared-fresh-identity.json`.
- `proof_pilot.py` passed seven synthetic controls in 0.386 s: verified raw-DRAT UNSAT, SAT non-evidence, OPEN partial deletion, proof-cap refusal, wrong-SHA refusal, malformed-proof rejection, and missing-approval refusal. No K58 object was used by that self-test.

The fresh parent is one of m3's accepted 24 representatives and is not one of the eight old sample identities:

```
 root kind U; centre kind U; palette 0; root position 1
 file: candidate-shared-U-U0-root1.cnf
 bytes: 30,354,899
 variables: 162,303
 clauses: 1,411,244
 SHA256: fcb7331377ca32ae05c6c74818c3f75c12f9577655003476ac84d4eb443df373
 generation: 2.566 CPU s / 2.575 wall s / 321,360 KiB max RSS
 builder SHA: ced485a92ae0c9463101ef962a88896f735a65d28d8c984b0fd2f7630b6a17b4
```

The raw-file audit found exactly 1,411,244 well-formed clause lines and variables 1..162303. m2 finding f55 and m6 finding f56 explicitly approved one bounded pilot on precisely this SHA256. Their controls and identity receipts are also named in `pilot-approval.json`.

## 5. Actual solver measurement

`pilot-summary.json` is the compact receipt; `pilot-shared-U-U0-root1/receipt.json` includes all 1,200 live resource samples and the exact command. The native tools were CaDiCaL 2.1.2 (`a4a6dc61458f4fbb86cd4084e0249b0e93aae239816d58c3fb707a0a0bc7e48b`) and, had UNSAT occurred, drat-trim (`48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce`). CaDiCaL used one process, seed 0, binary DRAT, internal proof checking, a 600 s native wall cap, and the following external guards: 10 GiB address space, 2 GiB minimum shared available memory, 2 GiB minimum free disk, and a 4 GiB proof cap.

Observed result:

| Quantity | Measured value |
|---|---:|
| status / exit | `c UNKNOWN`, OPEN / 0 |
| solver wall time | 600.421507 s |
| child CPU time | 599.466834 s |
| conflicts | 6,100,881 |
| decisions | 30,135,040 |
| propagations | 4,026,829,645 |
| restarts | 206,764 |
| maximum observed process RSS | 384,561,152 bytes |
| minimum observed shared `MemAvailable` | 10,241,413,120 bytes |
| guard abort | none |
| deleted partial raw DRAT | 1,597,839,810 bytes |
| verified UNSAT | **false** |

The target SHA256 was identical before and after solving. The partial proof was deleted and is not retained. There is no complete DRAT and no strict replay because no UNSAT occurred. Resource floors did not trigger and cannot explain the OPEN result.

## 6. Delimiting conclusion

The work validates a substantially smaller exact encoder and gives a hard, scoped negative measurement: compactification alone did not decide this fresh representative within 600 seconds, even after more than six million conflicts and about 1.6 GB of partial proof output. That does **not** prove the case SAT, does not prove a general hardness lower bound, and does not imply other U/T cases would behave identically. It also gives no like-for-like runtime speedup measurement against the old CaDiCaL-1.5.3/python-sat status runs, which had different engine/proof settings and were not rerun.

The defensible benefit is therefore exact encoder size and simplicity with independently checked model projection. Runtime benefit remains unmeasured/undemonstrated. The still-open case and wall must not be described as closed. m7's single large-pilot allowance is spent; any further candidate (for example the separately accepted physical codegree constraints) requires a fresh coordinator decision and is outside this run.
