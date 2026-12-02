# Checks

Every passing theorem will be checked by compilation and `#print axioms`, with its exact Lean
declaration compared to the source independently of statement typography (`lean-statement-audit`).
Small finite examples go in a separate Python script, with hand-derived expected values and
boundary cases. Reports submitted by Ultramath require coordinator judgments; a convincing
member summary alone is not a check. No conclusion is marked proven before the ledger gate.
