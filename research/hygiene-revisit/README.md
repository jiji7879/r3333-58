# Item D — bounded hygiene revisit

Start with [proof.md](proof.md). The bounded audit passed the siege ledger gate:
`PROVED #12`. It establishes which named defects remain present, plus 82 exact
checkpoint certificate replays and four strict closeout replays. It does not
revalidate the complete historical certificate collection, fix global tooling,
close a Ramsey case, or change a bound.

- `notes.md`, `ledger.md`: append-only result and check ledger with scope.
- `checks/`: independent helper results, original logs and durable member evidence.
- `checks/sources/m1` ... `m4`: read-only material from swarm `smx59ueb4`, reviewed
  through the reproductions found in the main notes and proof, not accepted by receipt.
- `work/reproduce.sh`: exact command sequence. It assumes the still-present named
  `.scratch` certificate tree and swarm proof inputs. It does not run a queue.
- `checks/sources/m3/K58`: all 110 `.lean` sources elaborated in the clean build;
  `forced_build.log.gz` and `.times` identify its successful results. No `.olean`s.
- `work/dratfixture`, `work/receipt-fixture`, `work/cache-controller`: tiny negative
  controls and receipts, not production proofs.

The source tree was at pushed commit `35c848eec0f77658328a231b11f47631928f5e2d`
when this part began. Untracked unrelated work was deliberately excluded.

Important omitted verification: 79,182 checkpoint proof objects without locally
matching certificates, ten other closeout terminals, the optional generated Lean
replay tree, and a fresh upstream catalogue build. Some receipt populations outside
this project were not inspected. `drat-trim -w` is not a safe replay flag and `-W`
is not a blanket fix. Production source was not modified.
