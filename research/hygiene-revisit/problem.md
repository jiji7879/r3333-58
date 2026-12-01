# Revisit D: hygiene double-checks

Goal: establish which hygiene defects are present now, which are historical, and what still
requires a strict replay to be used as a closure. Cover: drat-trim -w corruption, cached
nonterminal statuses, cited Lean theorems outside the build/axiom registry, and producer-receipt
loopholes (--require-cadical and verify without checker). Every acceptance of a new closure
must have strict evidence; manifest/index alone never certifies it.

Swarm smx59ueb4 directions: DRAT flags/checkpoint, cache controller, Lean registration,
receipts. Coordinator independently runs tests and any bounded replacement replay; no mass queue.
