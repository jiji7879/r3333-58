# Case 1500 residual outcome

The exact negative residual with SHA-256
`222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9`
was run with Kissat 4.0.4 using `--unsat --factor=false --time=600`.
It returned `s UNKNOWN`, return code 0, after a full 600-second wall limit.
The receipt records `proof_retained=no`; `work/case1500-neg-D2-union-ge3.drat`
does not exist. There is no SAT or UNSAT model/verdict and no certificate.
The original case 1500 parent remains OPEN. This does not change the certified
positive-branch result, the six independent parent exclusions, or any ledger.
