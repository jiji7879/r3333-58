import K58.CountedSenderReady

open K58
open K58.SequentialCounter
open K58.SemanticAssembly
open K58.R3Counter

def dumpCounter (k : Fin 15) : IO Unit := do
  let step? := targetSuffixSteps[16 + 2*k.val]?
  match step? with
  | none => IO.println s!"MISSING {k}"
  | some s =>
    IO.println s!"STEP {k.val} {s.oldTop} {s.newTop}"
    for i in List.range 41 do
      IO.println s!"INPUT {i} {emittedCounterAtoms k i}"
    for c in s.clauses do
      let fields := c.map (fun (l : Bool × Nat) => if l.1 then toString l.2 else "-" ++ toString l.2)
      IO.println (String.intercalate " " fields ++ " 0")

#eval for k in List.finRange 15 do dumpCounter k
