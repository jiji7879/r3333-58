# M2 result: exact compact red-link witness, with an OPEN fresh pilot

## Outcome

I produced and independently validated a shared-role encoding that reduces the
exact six-witness U/U0/root1 case from **3,981,416 to 1,411,244 clauses**
(-64.5542%) and from 164,277 to 162,303 variables (-1,974), without changing any
physical base clause, pin, root cell, red-link requirement, or degree/support
cap. The 445,646-clause no-witness base is unchanged.

The one approved fresh 600-second proof-producing pilot was **OPEN**. It does
not establish a solver speedup, refute this case, close any wall row, or change
the `R(3,3,3,3)` bound/status.

## Construction

For each old template chart `(k,pi)`, independently constructed vertex
bijections establish `T_k[q_i,q_j] = pi(T_k[i,j])` on real edges. Combining `q`
with a colour-preserving automorphism `h` gives `newpos=h∘q`, identity palette,
and host 0 at one of 12 root-orbit representatives. The same physical hosts and
edges are retained; this is local auxiliary relabelling, not a global colour or
vertex quotient.

Each witness now has 643 auxiliaries: 12 one-hot `(k,R)` selectors, one U/T flag,
and `42*15` shared outside-role variables. Selector occupancy represents host 0;
outside red/role equivalence and both injectivity directions are retained.
Root-support clauses force every active host into the role class prescribed by
its already pinned physical root colour.

The 141,834-clause union-gluing bank is complete: active mapped endpoints are
forced by root support into the selected state's domain, whose required
incidence is in the union. Mixed U/T requirements use the kind flag. Old-to-new
valuations use `newpos`; new-to-old valuations decode the unique normalized
state with identity palette. The full two-direction argument is in
`ROOT_SHARED_PROOF.md`.

## Independent validation and exact identities

* Author controls: 180/180 old `(kind,palette,root)` source valuations and 12/12
  reverse original-witness valuations passed; wrong colour, wrong host arms and
  wrong root occupancy failed. A separate 180-spec semantic backtracker found
  zero embeddings for the deliberate `(16,17): 3 -> 1` non-red flip.
* Independent m6 `shared_acceptance.py`: the same 180 forward + 12 reverse
  checks passed in 11.332 process-CPU seconds, with wrong-colour/arm/root
  controls. Receipt: `m6/receipts/shared-acceptance.json`.
* m5/m7/m6 independently checked clause arithmetic. All 12 fixed states also
  retain all 17,472 accepted fixed-branch incidence clauses (209,664 checked
  occurrences, zero missing) in `branch_union_receipt.json`.
* Reference U/U0/root0 canonical DIMACS: 162,303 variables, 1,411,244 clauses,
  30,354,899 bytes, SHA-256
  `f8242345018ddc1786c90a1da13514055c6637d49593221be0288540631114db`.
  No-witness base SHA-256 is
  `d67c7f23cc081ddfb6e1eb8f2d1f4a118a7d05058c37b27e9ee5b37d6edcfee1`.
* Fresh pilot target U/U0/root1: same size, SHA-256
  `fcb7331377ca32ae05c6c74818c3f75c12f9577655003476ac84d4eb443df373`.
  m2/m6/m7 generators independently reproduced the exact bytes.
* Generator `root_shared.py` SHA-256:
  `87e9a6d0400009780654388ded4f92d8c4928331769f1e56aea1022580579898`.

## Fresh solver evidence (exactly one m7 pilot)

Exact target: `m7/candidate-shared-U-U0-root1.cnf`, hash above, all six centres
2..7, no m4 extra counters. Native CaDiCaL 2.1.2, seed 0, proof enabled:

| quantity | result |
| --- | ---: |
| status | **OPEN** (`c UNKNOWN`), not SAT/UNSAT |
| wall / solver-process CPU | 600.421507 / 599.466834 s |
| conflicts / decisions | 6,100,881 / 30,135,040 |
| propagations / restarts | 4,026,829,645 / 206,764 |
| maximum observed process RSS | 384,561,152 bytes |
| resource-cap abort / target hash change | none / none |
| unverified partial proof deleted | 1,597,839,810 bytes |
| retained raw DRAT / verified replay | none / none (correctly, no UNSAT) |

The complete raw receipt is `m7/pilot-shared-U-U0-root1/receipt.json`; M2 did
not run a retry or a baseline timeout. Consequently the measured structural
benefit is exact, while comparative runtime benefit remains undemonstrated.

The `(15,14,14,14)` wall and its 352 live rows remain unfinished. This report
makes no 144-case closure, production-UNSAT, wall-closure or Ramsey claim.
