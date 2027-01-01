import ViewIntervalTest
namespace Cache
namespace ViewInterval
open ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

def mergeOne (v : View Nat Unit) :=
  if v.2.length=1 then 0 else v.1.length

theorem gap :
    [0,1,2].map (fun d => Compile.test longer (old id d mergeOne) id SingletonTrace.enough)
      =[true,false,true] := by
  decide +kernel

theorem exactEnd :
    depths records longer id [a0,a1] SingletonTrace.enough=[0,1] ∧
    limit records=2 := by
  decide +kernel

theorem examples :
    depths previous records id [a0] SingletonTrace.enough=[0] ∧
    depths records [] id [a0,a1] SingletonTrace.enough=[0,1,2] ∧
    depths previous [[a1]] id [a0] SingletonTrace.enough=[] := by
  decide +kernel

#print axioms gap
#print axioms exactEnd
#print axioms examples
end ViewInterval
end Cache
