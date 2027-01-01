import BudgetLabel
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}

def raise (m : Nat) (c : Cap K) : Cap K :=
  ⟨c.entries,(m+1)*c.bytes+m,fun k => (m+1)*c.weight k⟩

theorem sumRaise (m : Nat) (c : Cap K) (v : List K) :
    (v.map (raise m c).weight).sum=(m+1)*(v.map c.weight).sum := by
  induction v with
  | nil => simp
  | cons k v ih => rw [List.map_cons,List.sum_cons,ih,List.map_cons,List.sum_cons,Nat.mul_add];rfl

theorem fitsRaise (m : Nat) : Fits (raise m c) v ↔ Fits c v := by
  rw [Fits,Fits,sumRaise]
  apply and_congr_right
  intro _
  apply and_congr_right
  intro _
  change (m+1)*_ ≤ (m+1)*c.bytes+m ↔ _
  rw [← Nat.lt_succ_iff,Nat.succ_eq_add_one, Nat.add_assoc,← Nat.mul_succ,Nat.mul_lt_mul_left (by omega : 0<m+1)]
  exact Nat.lt_succ_iff

theorem same (m : Nat) : Can R i (raise m c) ↔ Can R i c := by
  simp only [Can,Implements,fitsRaise]

#print axioms sumRaise
#print axioms fitsRaise
#print axioms same
end BudgetOrder
end Cache
