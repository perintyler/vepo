import MixTable
namespace Envelope
namespace Mixture
open Cells Copies
variable {I : Nat → Prop} {H G A : Row} {j x n m p q B : Nat} {w : Word}
open Tie

theorem used : Used face (table false) 3 0 :=
  ⟨[3,4],by simp [Over,face],by simp,by decide,6,tieWins _⟩

theorem gap : dist (table true) 3 0 + 1 = dist (table false) 3 0 := by
  have a := (shortest (reached used)).1
  have b := (shortest (reached ((invariant ((Duel.history (bound _) (bound _)).mp
    identical).2).mp used))).1
  simp [table,face] at a b
  omega

theorem noJoin :
    ¬∃ A, Bound face A 5 ∧ Delay face (table false) A ∧ Delay face (table true) A ∧
      Substitutable face (table false) A := by
  rw [share (bound _) (bound _) identical]
  intro z
  have := z _ _ used
  have := gap
  omega

theorem noInterior (a : 0<p) (b : 0<q) :
    ¬∃ A, Bound face A 5 ∧ Above face p q (table false) (table true) A ∧
      Substitutable face (table false) A :=
  obstruct (bound _) (bound _) identical a b used (.inr gap)

#print axioms noInterior
#print axioms noJoin
end Mixture
end Envelope
