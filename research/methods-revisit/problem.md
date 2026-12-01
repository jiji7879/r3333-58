# Revisit B: no-speedup verdicts formerly measured between two UNKNOWN runs

Goal: distinguish structural neutrality from actual timing measurements on instances that do
close. Re-test completed-run counterparts of SBVA, the independent-set selector encoding,
the 116-cell Hall cut, and compact degree caps. Preserve the corrected-static-lex result
from A3 rather than repeating it. Assess what remains untested for RoundingSat/direct PB,
full/pinned maximal-colour normal form, and other named experiments, with precise scope.

Only completed, independently replayable UNSATs count as closures. For modelling / semantic
extensions, test the bridge explicitly. Fixed solver counters at equal seeds are primary;
wall time is secondary under the A3 measured noise. No ledger row changes are allowed.
