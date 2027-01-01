import ViewLoopTest
namespace Cache
namespace ViewLoop
open ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {R T : Moves O K E} {a : Arc O K E}
  {arcs : List (Arc O K E)}

def previous := [[a0]]

theorem needsChange :
    run previous records id 0 clock 0 SingletonTrace.enough=true ∧
    Compile.policy previous (old id 0 clock) id 1=[] ∧
    resident previous records id 0 clock 0 1=[0] := by
  decide +kernel

theorem constantFails :
    run previous records id 0 blur () SingletonTrace.enough=false ∧
    ViewIndex.valid previous records id 0 blur SingletonTrace.enough=true := by
  decide +kernel

theorem errorHit : run previous [[(.error (),true)]] id 0 clock 0 SingletonTrace.enough=false := by
  decide +kernel

theorem atPositive :
    run records longer id 1 clock 0 SingletonTrace.enough=true ∧
    run records longer id 2 clock 0 SingletonTrace.enough=false := by
  decide +kernel

#print axioms needsChange
#print axioms constantFails
#print axioms errorHit
#print axioms atPositive
end ViewLoop
end Cache
