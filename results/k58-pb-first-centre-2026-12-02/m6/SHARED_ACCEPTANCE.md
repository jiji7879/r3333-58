# Independent acceptance of the shared-role K58 witness

## Outcome

m6 independently accepts m2's shared-role witness as projection-equivalent to
the supplied `pb58w.F.witness`, under exactly the supplied root/cell pins.
It also accepted the exact fresh six-witness formula now assigned to m7's pilot.
This is an encoding result, not yet a solver result or a K58 case closure.

Source under test: `../m2/root_shared.py`, SHA-256
`87e9a6d0400009780654388ded4f92d8c4928331769f1e56aea1022580579898`.

## Why the physical projection is unchanged

For an original placement `P` of kind `k` and palette `pi`, m6 independently
computes a vertex permutation `q` with
`T_k[q(i),q(j)] = pi(T_k[i,j])`. It then composes with a colour-preserving
automorphism `h` sending the old host-0 role to its orbit representative. The
new placement is `N[h(q(i))] = P[i]`. These are the 12 states: U roots 0,1,2
and T roots 0,1,2,4,5,6,7,9,12.

The image of `N` equals the image of `P`. No physical vertex, edge colour,
cell, centre-1 pin, or other witness is changed. The reverse realization uses
identity palette, which is one of the original six palettes. This is local
auxiliary normalization, not a global palette or host-symmetry quotient.

The shared formula has 12 one-hot state variables, one U-kind flag, and
`42*15` outside-host roles. Host 0 is represented by the selected root role.
The clauses retain all of the following:

* every outside role implies a red centre edge, and every outside red host has
  a role;
* host and position injectivity, and coverage of every non-root role;
* selected-root occupancy and the root-cell domain of every active role;
* the finite union of template-edge implications over the 12 states.

Root support proves that an assigned host's root cell is admitted by the
selected state. Thus, for each assigned pair, the union contains precisely the
selected state's required physical edge colour. If a domain admits both kinds
with different colours, the U-kind flag selects the right implication. An
unguarded clause from an unrelated domain is never instantiated under that
selected state. Position coverage includes the selected root selector, and
root-occupancy clauses prevent an outside host from also filling that role.
Consequently the decoded support is exactly host 0 plus 14 outside red hosts,
not a count-only relaxation. Selecting a state reconstructs a full original
selector/template-colour/`43*15`-mapping valuation.

At six independent centres these re-extensions compose without changing the
existing physical or cardinality auxiliaries. The complete physical/base
projection is therefore preserved in both directions.

## Independent checks completed

`shared_acceptance.py` does not call m2's control implementation and invokes no
solver:

* all 180 original `(k,pi,old-root)` placements produce explicit satisfying
  valuations of the new CNF, and all 12 normalized targets are reached;
* all 12 normalized states produce explicit satisfying valuations of the
  original 972-variable, 589,295-clause CNF;
* all `12*91 = 1,092` selected-state/non-root-pair combinations have their
  exact required physical gluing clause, either unguarded or with the correct
  kind guard, in the actual generated CNF;
* exhaustive semantic enumeration finds zero embeddings over all 180 original
  choices after the deliberate non-red flip `(16,17): 3 -> 1`;
* deliberately wrong host arms and an illegal outside host at the selected
  root role are rejected.

The final completed semantic run took 11.566 process-CPU seconds and 11.656
wall seconds. Two optional, repetitive full-valuation pair scans exceeded 30
seconds and yielded no receipts; they are not evidence. They were replaced by
the exact generated-clause lookup above. Small positive/negative permutation
controls, both template identities, and earlier alternative-bank checks are in
`semantic.py`, `controls.py`, and `SEMANTICS.md`.

## Exact fresh artifact and byte identity

The fresh case is root U, centre `(U, palette 0, root position 1)`, one of m3's
24 retained representatives and not one of the eight old timed samples.
`shared_identity.py` rebuilt it from m2's source and compared every generated
byte with m7's independently written CNF:

| property | value |
| --- | --- |
| unchanged attached base | 158,445 variables / 445,646 clauses |
| new full formula | 162,303 variables / 1,411,244 clauses |
| canonical DIMACS SHA-256 | `fcb7331377ca32ae05c6c74818c3f75c12f9577655003476ac84d4eb443df373` |
| independently byte-compared clauses | 1,411,244 |
| m7 target size | 30,354,899 bytes |
| identity-build time | 2.055 process-CPU s / 2.160 wall s |

The supplied six-witness formula has 164,277 variables and 3,981,416 clauses;
an actual identity rebuild gave SHA-256
`0981092e7cc9cd7204b5ac437138b6b247ce326ce7a51070dc80520683812a96`.
The shared formula therefore has 2,570,172 fewer clauses (64.55%) and 1,974
fewer variables. There are no m4 counters or overlap add-ons, and witnesses
remain at all six centres 2..7. Generation size and build time are not solver
speed evidence.

The earlier accepted 12-copy-bank alternatives and their exact SHAs are kept
in `SEMANTICS.md`; they are dominated by this shared-role candidate and were
not selected for the production pilot.

## Fresh pilot outcome and delimiting result

m7 ran the one approved, guarded, single-process CaDiCaL 2.1.2 pilot against
exactly the fresh CNF above. m6 read the terminal receipt and independently
confirmed that the partial proof was absent afterward. The result is **OPEN**,
not SAT or UNSAT:

* 599.466834 child process-CPU seconds and 600.421507 wall seconds;
* 6,100,881 conflicts in the terminal CaDiCaL log;
* 384,561,152 bytes maximum process RSS observed by the guard;
* a 1,597,839,810-byte partial DRAT deleted, with no replay and no refutation.

The CNF hash after the run was unchanged. The m7 receipt SHA-256 is
`ae4e819d18c75de58e8593d0f8b6a86324900bcd72da4c4979939b634401f856`;
the terminal log SHA-256 is
`9b984c32d1a6a7d2d85872b9f04f931de014a7d70c11df0622efab2b8b7e9da9`.
A compact independently extracted record is `pilot_outcome.json`.

Thus the precise delimiting result is: an independently projection-equivalent,
64.5542%-clause-reduced encoding with all six full witnesses still returned
OPEN on the fresh representative within the allowed 600-second pilot. No old
baseline was rerun, so this is not a like-for-like solver speed measurement.
No satisfiability inference, case closure, or advance on the
`(15,14,14,14)` wall or actual `R(3,3,3,3)` status follows.

Reproduce the local checks from this directory:

```sh
python3 shared_acceptance.py --output receipts/shared-acceptance-final.json
python3 shared_identity.py
```

The second command reads m7's 30 MB target and writes only m6's `receipts/`.
