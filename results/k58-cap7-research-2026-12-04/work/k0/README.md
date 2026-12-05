# Finite K15 balance certificate

## Theorem checked here

Every good three-colouring of $K_{15}$ has deficiency profile $(5,5,5)$:
five vertices of degree 4 in each colour, and consequently 35 edges in each
colour. This follows from the exhaustive normalized finite cover:

* one prescribed colour-0 deficiency set $X_0=\{0\}$, covering $k_0=1$;
* all 91 sets $X_0=\{0,a,b\}$ for $1\le a<b\le14$, covering $k_0=3$.

Each of these has 91 free graph edges after root normalisation. All 92 resulting
CNFs are UNSAT. Every proof has been replayed independently with the trusted
`drat-trim` under `.ultramath/smx2ohdb1/m6/bin/drat-trim`, requiring `s VERIFIED`.
There are no UNKNOWN or SAT cases. A balanced U15 positive control is SAT.
$coverage.json$ in `checks/` verifies all 92 expected pairs.

Since $\sum_c k_c=15$, this gives $(k_0,k_1,k_2)=(5,5,5)$ and 35 edges in every
colour. The averaged local statement is **not** an isomorphism classification of K15
graphs. The accepted two-template classification already implies the same
$35$-edge count, so this computation is an independent derivation of a known
fact, not a necessary new computation for the campaign. It does not prove cap-7.

For any nonred colour $c$ in the uniform branch, the corresponding codegree sum
is exactly $58\cdot35=2030$, so its mean is 5 and its total cap-deficit is 812.
The pointwise local identity is only
$$\sum_{z\in N_c(y)}q(y,z)=60+a_c(y),\qquad a_0(y)+a_1(y)+a_2(y)=30,$$
where $a_c(y)$ counts the different links $R(x)$ containing $y$ in which $y$
has colour-$c$ degree 5. The finite theorem gives $\sum_y a_c(y)=58\cdot10$
for fixed $c$, not $a_c(y)=10$ at each vertex. Thus only the averaged local
sum is 70, and it gives the global codegree sum by summation over $y$.
No pointwise $60+a_c(y)=70$ assertion is used or claimed here; its appearance
in an earlier version was an invalid inference.
No extra use of U15/T15 as a classification assumption is needed for these
statements; they come from the finite proof over all normalized good K15 graphs.

## Evidence

`replay_k0.py` regenerates the exact 92 CNFs, records CNF/proof hashes, and
reuses a case only when both hashes match an existing verified record. New
solver runs are accepted only after the trusted checker replays their proofs.
A crash or timeout leaves an explicit unverified record, never a closure.

The summary and full JSONL payload in `checks/` hold the 92 input/proof hashes
and independent verifier outcomes. `coverage.json` independently checks the
case set and all proof-file hashes. `templates.log` reruns the corrected
trade/Aut audit. `replay.log` contains per-case trusted-checker results.

The large raw CNFs and ~4.14GB of raw DRATs stay under
`.scratch/k58-cap7-k0-proof/`, outside Git. No proof is claimed from a solver
status line or an unchecked archive. `proof.md` and the audit scripts record
the original mathematical description; its intermediate conditional wording
is superseded by the completed finite verification here.

## Reproduce

Required: the pinned Python with `python-sat` 1.9.dev22, CaDiCaL at
`/opt/lean/bin/cadical`, and the trusted Drat checker whose path is provided
in the replay script. The script uses these known local binaries and does not
install anything.

From repository root:

```sh
export PYTHONDONTWRITEBYTECODE=1
.scratch/k58/.venv/bin/python results/k58-cap7-research-2026-12-04/work/k0/replay_k0.py
```

The generator and positive control import `k0_cert.py` from this same package
folder, not from a swarm directory. Existing verified cases are reused by exact
hash; re-running all after removing generated inputs would recompute the finite
proof (roughly 40 minutes on the current machine), not just its checks.
