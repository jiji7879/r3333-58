# Submission report: row 06861 local-D structure

## New mathematical result

`WallRowD.lean` proves three new consequences without Theorem C:

1. `triple_restricted_outside_four`: at $K_{58}$, for pairwise non-$c$-joined
   $x,y,z$ with $|Z_x|=15$ and $Z_y,Z_z\subseteq Z_x\cup U$,
   $|(Z_y\cap U)\cup(Z_z\cap U)|\ge4$.
2. `lemmaD_three_outside_nine`: at a 15-point base, $D_3$ forces the three
   partners' outside biUnion to have at least nine points.
3. `lemmaD_three_family_restricted_nine`: representatives may be enlarged to
   an arbitrary sender family before restriction to $U$, retaining the
   nine-point lower bound.

Lean compilation succeeds. Each declaration reports exactly
`[propext, Classical.choice, Quot.sound]`; see `work/lean-build.log`.

For row 06861, $M=N_1(17)$ has 15 points and 18..32 are pairwise
non-colour-1 joined with 17. On the exact 27-point outside universe, this gives
105 pairwise lower bounds 4. Since all three non-1 colours occur at 17 (degree
sum 42 and degree cap 16), it also gives a global union lower bound 9. More
strongly, every rainbow sender triple has outside union at least 9. Full
proofs, orientation checks, and an exact abstract-set separation from the old
overlap-15 family are in `MATHEMATICS.md`.

## Exact strengthened object

`work/06861-c18-dfull.cnf` is the frozen parent plus C18 and exact Tseitin/cardinality
encodings of all 105 pair constraints, the global constraint, and all 455
six-orientation guarded rainbow constraints. The parent and C18 are unchanged
as a prefix; no cap or unsafe balance assumption is used.

* frozen parent: `90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae`;
* final CNF: `be4d419509323419c4612a47ca78bd9c24fd1cfcf466b6ac2c6894813dd70883`;
* 121,397 variables, 417,483 clauses, 8,709,332 bytes.

`build_dpair.py`, `build_dfull.py`, `verify_dpair.py`, `verify_dfull.py`, and
`verify_all.sh` reproduce it. Both independent encoding audits pass, including
all 455 rainbow blocks, all 27 colour patterns, exact OR equivalences, and
counter boundaries. All new variables above the old 19,533 are fresh.

## Solver outcome and scope

Two bounded runs on this identical new target were inconclusive: CaDiCaL
2.1.2, `c UNKNOWN` at 600 s with 2,850,177 conflicts; Kissat 4.0.4, `s UNKNOWN`
at 600 s with 3,617,939 conflicts. The incomplete traces were hashed and
deleted, never DRAT-replayed. There is no new exclusion, SAT model, or
runtime-improvement claim. The C18/orbit bridge remains necessary for any
future full-row inference from a DRAT proof.

The frozen cover remains 101,594 CERTIFIED / 11,585 OPEN; the second-sender
state remains 65,790 / 28,738 / 8,061. No production ledger was modified.
See `PILOT.md` and `work/solver-receipts.json`.
