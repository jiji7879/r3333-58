import K58.CountedSenderReady

open K58
open K58.SemanticAssembly
open K58.SenderReady

def dumpCriticalCounter (k : Fin 16) : IO Unit := do
  match targetSuffixSteps[k.val]? with
  | none => IO.println s!"MISSING {k.val}"
  | some s =>
    IO.println s!"STEP {k.val} {s.oldTop} {s.newTop}"
    let xs := inputAtomsOf s.clauses s.oldTop
    for i in List.range xs.length do
      IO.println s!"INPUT {i} {xs.getD i 0}"
    for c in s.clauses do
      let fields := c.map (fun (l : Bool × Nat) => if l.1 then toString l.2 else "-" ++ toString l.2)
      IO.println (String.intercalate " " fields ++ " 0")

#eval for k in List.finRange 16 do dumpCriticalCounter k
