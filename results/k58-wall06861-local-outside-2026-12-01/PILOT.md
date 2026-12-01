# Exact full-local-D pilot: UNKNOWN at 600 seconds

**Outcome: no SAT/UNSAT verdict and no exclusion.** This was one run on the new
full local family, not a rerun of the bare parent, C18, or the old near-copy
formula.

| item | value |
|---|---|
| input | `work/06861-c18-dfull.cnf` |
| input SHA-256 | `be4d419509323419c4612a47ca78bd9c24fd1cfcf466b6ac2c6894813dd70883` |
| variables / clauses / bytes | 121,397 / 417,483 / 8,709,332 |
| engine | CaDiCaL 2.1.2, `/opt/lean/bin/cadical` |
| binary SHA-256 | `8e92f427cfb72072fc605ec6d5f641443c35921b29c39ab2f027776cd533afce` |
| command | `/opt/lean/bin/cadical -t 600 work/06861-c18-dfull.cnf work/pilot.drat` |
| solver processes before launch | 0 |
| return code / log verdict | 0 / `c UNKNOWN` |
| wall / process time | 600.06 / 396.09 seconds |
| conflicts / decisions | 2,850,177 / 6,762,048 |
| peak RSS | 173.76 MiB |
| incomplete DRAT bytes | 504,766,268 |
| incomplete DRAT SHA-256 | `055d683b514e5f6f721a40035baa3558feb78338cf0ff6673893da5a8b1391bf` |

The exact solver output and native resource record are
`work/pilot.cadical.log`, `work/pilot.time`, `work/pilot.exit`, and
`work/pilot-sha256.txt`. The incomplete trace was fingerprinted and then
deleted. **It was never given to DRAT-trim and is not a certificate.** No SAT
model was obtained. The run does not establish that this formula is easier or
harder than the earlier C18 target; its CPU utilization was 66%, so only the
recorded wall/process measurements are reported, not a speed comparison.

Reproduce the accounting without solving:

```sh
printf '%s  %s\n' \
  be4d419509323419c4612a47ca78bd9c24fd1cfcf466b6ac2c6894813dd70883 \
  work/06861-c18-dfull.cnf | sha256sum -c -
rg '^c UNKNOWN$' work/pilot.cadical.log
test "$(cat work/pilot.exit)" = 0
test ! -e work/pilot.drat
```

The row remains OPEN and no full-row formula exclusion is claimed. Frozen
cover: 101,594 CERTIFIED / 11,585 OPEN. Separate second-sender state: 65,790
exclusions / 28,738 effective cases remaining / 8,061 open hard parents.

## Second and final pilot: Kissat 4.0.4, also UNKNOWN

After the CaDiCaL run, one different-engine run was made on the identical new
input (still no bare-parent/C18 rerun). Exactly one solver was active before
launch, so this run was the second and last concurrent solver.

| item | value |
|---|---|
| engine | Kissat 4.0.4, frozen campaign binary |
| binary SHA-256 | `b77de62fb1945d2ffab165b1f05e25c9e8ae7fc43de3a4fb8346fc2c9954097f` |
| command | `kissat --unsat --factor=false --time=600 work/06861-c18-dfull.cnf work/kissat.drat` |
| return code / log verdict | 0 / `s UNKNOWN` |
| wall / process time | 600.00 / 388.00 seconds |
| conflicts / decisions | 3,617,939 / 25,952,344 |
| peak RSS | 104 MiB (106,216 KiB by `/usr/bin/time`) |
| incomplete DRAT bytes | 465,637,216 |
| incomplete DRAT SHA-256 | `51d08ebfafcc49c5cf79c6adc8b449d5100a9c825f52b5dac3f785d480be8955` |

Records: `work/kissat.log`, `work/kissat.time`, `work/kissat.exit`,
`work/kissat-sha256.txt`. This incomplete trace was likewise fingerprinted and
deleted without DRAT replay. No more pilots are planned in this direction.
Both engines' results are inconclusive; neither is evidence for or against a
Ramsey-bound conclusion.
