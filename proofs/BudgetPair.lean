import BudgetShared
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

open Cache.Compile

def letter (k : Nat) (b : Bool) : Event Nat Unit := (.ok k,b)

def sample : List (List (Event Nat Unit)) :=
  [[letter 0 false,letter 1 false,letter 0 true],
   [letter 0 false,letter 1 false,letter 1 true],
   [letter 0 false,letter 2 false,letter 0 true,letter 2 true]]

def label (fine : Bool) : Label Nat Unit Nat :=
  fun q t =>
    if q.length=2 then
      if (q[1]?.bind fun x => x.1.toOption)==some 2 then 4
      else if fine && (t.head?.bind fun x => x.1.toOption)==some 1 then 5
      else 2
    else if q.length=3 && (q[1]?.bind fun x => x.1.toOption)==some 2 then 6
    else q.length

def holds (u : Bool) (d : Cap Nat) := Can (Edges (corpus sample) (label u) id)
  (Init (corpus sample) (label u)) d

theorem compute {u : Bool} {d : Cap Nat} :
    holds u d ↔ Compile.test sample (label u) id d=true := by
  rw [Compile.law,Obligation.extend]
  rfl

def splitCost : Cap Nat := ⟨2,1,fun k => if k<2 then 1 else 0⟩

set_option maxRecDepth 8000 in
set_option maxHeartbeats 1000000 in
theorem examples :
    holds false ⟨2,0,fun _ => 0⟩ ∧ ¬holds true ⟨1,0,fun _ => 0⟩ ∧
    holds true splitCost ∧ ¬holds false splitCost := by
  simp only [compute]
  decide +kernel

#print axioms compute
#print axioms examples
end BudgetOrder
end Cache
