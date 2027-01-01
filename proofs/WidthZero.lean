import WidthSharp
namespace Envelope
namespace Width
namespace Sharp
open Duel Duel.Data

def solo := row [1] [0] (fun _ _ => some 1)
def absent := row [1] [] (fun _ _ => some 1)

theorem empty : Leaves.ReachEq (visible [1]) solo absent ∧
    UpTo (visible [1]) solo absent 0 ∧ (∀ w, Improves absent solo w) ∧
    ¬Substitutable (visible [1]) solo absent := by
  have never (x i n : Nat) : ¬absent x i n := by simp [absent,row,restrict]
  refine ⟨?_,?_,?_,fun a => ?_⟩
  · simp [Leaves.ReachEq,visible,solo,absent,Reach,row,restrict]
  · rintro w _ l ⟨s,t,g⟩
    have p : s=[] := by simpa using g
    subst s
    have : w=[] := by simpa using t
    subst w
    contradiction
  · rintro (_|⟨x,w⟩) i n h
    · exact ⟨i,n,h,.inr ⟨rfl,Nat.le_refl _⟩⟩
    obtain ⟨p,_,e,_⟩ := h
    exact False.elim (never _ _ _ e)
  have f := (Duel.history (bounded (.inl rfl)) (bounded (.inr rfl))).mp a
  have e : Sum solo [1,1] 0 2 := make _ (by simp [solo,row,restrict])
  obtain ⟨j,n,⟨p,_,z,_⟩,_⟩ := directional.mp (pureLaw.mp f.2).1 [1,1]
    (by simp [Over,visible]) (by decide) _ _ e
  exact never _ _ _ z

#print axioms empty
end Sharp
end Width
end Envelope
