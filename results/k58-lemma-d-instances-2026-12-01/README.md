# Lemma D: exact parent-instance corroboration

This package implements and independently audits the $F_{18}/F_{19}$ part of
[the verified Lemma D package](../k58-lemma-d-2026-12-01/README.md).

For parents 1166, 1825 and 1828, each $F_x$ is the exact `row.cnf` plus that
parent's 47 case units and 16 clauses expressing overlap at most 14 with the
fixed 16-point $Z_{17}$. All six formulas are UNSAT, and all six complete
`drat-trim` outputs report `s VERIFIED` with zero RAT lemmas in core.

* Independently rebuilding all six formulas regenerated a byte-identical
  `manifest.json`; the independently retained CNF copies are supplied in
  `out/*.cnf.gz` and match that manifest after decompression.
* The coordinator independently replayed **1166/F19** in a separate directory:
  `s VERIFIED`, correct CNF and raw-proof hashes, zero RAT core, 111.876 s wall
  including decompression and hashing. See
  `independent-replay-1166-19.log`.
* Member-level fresh replay times for all six were 105.838, 104.032, 241.272,
  237.091, 381.760 and 398.860 seconds respectively. For 1825 and 1828, these
  replayed the already accepted bare-parent DRATs against the extended
  formulas; they are logical consequences of the old proofs, not new parent
  exclusions. The 1166 guard proofs already existed as well.

The guard semantics were checked over all $2^{16}$ assignments per parent:
65,519 satisfy overlap at most 14, and exactly 17 (the sixteen 15-subsets plus
the full 16-set) falsify it. The three root triangle clauses force 17, 18 and
19 to be pairwise non-colour-1 joined. Consequently, UNSAT of $F_{18}$ and
$F_{19}$ gives overlap at least 15 at both vertices, outside sets of size at
most one each, and a union of at most 18. The verified triple corollary of
Lemma D requires at least 19. **$F_{20}$ is unnecessary for this alternate
semantic reduction.**

## Scope and ledgers

This is corroboration of a conditional alternate route, not a new closure.
All three bare parents were already excluded by their independently certified
direct row proofs. The frozen cover remains **101,594 CERTIFIED / 11,585 OPEN**;
the separate second-sender state remains **65,790 exclusions / 28,738 effective
cases remaining / 8,061 open hard parents**. No Theorem C, capped-to-row
transfer, timeout inference, new row status or Ramsey-bound conclusion is used.

`REPORT.md` gives the full formulas, exact CNF hashes and semantic argument.
`summary.json` is the machine-readable receipt summary. `manifest.json` names
the retained proof archives and their raw/compressed hashes; the large proofs
are deliberately **not committed to Git**. The original checker transcripts
retain their absolute artifact paths for provenance.

## Reproduce

From the repository root:

```sh
# Quick: regenerate all formulas, exhaust guard semantics, verify CNF/archive
# identity and all six existing checker receipts. No large DRAT is decompressed.
bash results/k58-lemma-d-instances-2026-12-01/verify.sh

# Full: also decompress and independently re-run all six DRAT checks.
bash results/k58-lemma-d-instances-2026-12-01/verify.sh --replay-all
```

The six actual full-replay commands are:

```sh
for c in 1166 1825 1828; do
  for x in 18 19; do
    python3 results/k58-lemma-d-instances-2026-12-01/verify_guards.py --replay "$c" "$x"
  done
done
```

The generator uses the established row encoder and the retained trusted
`drat-trim` executable named in the script. Temporary raw proofs are deleted
after each check; the original compressed proof archives remain unchanged.
