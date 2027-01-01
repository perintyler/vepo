import CoverRetry
namespace Envelope
namespace AdaptiveCover
open Transcript PairOracle Conflicts
variable {Q R X I : Type} {m k e : Nat} {P : I → Nat → Prop} {F : I → Nat → X}

def Default (m : Nat) (A : Nat → X → Prop) (l : Nat) :=
  (∀ i, Scalar.privateID m i → ∃ y, A i y) ∧
  ∃ y, ∃ xs : Word, xs.length≤l ∧ ∀ i, Scalar.privateID m i → i∉xs → A i y

theorem relational (m : Nat) (A : Nat → X → Prop) (e k : Nat) :
    Solve m (Target.observe m) A e k ↔ Default m A (2*(k-e)) := by
  classical
  rw [deterministic]
  constructor
  · rintro ⟨G,a,b⟩
    obtain ⟨y,_,l⟩ := (Promise.exactPrice _ _ _ _).mp b
    refine ⟨fun i p => ⟨G i,a i p⟩,y,_,l,fun i p v => ?_⟩
    have t : G i=y := Classical.byContradiction fun h => v (Promise.listed.mpr ⟨p,p,h⟩)
    rw [← t]
    exact a i p
  rintro ⟨a,y,xs,l,u⟩
  let G := fun i => if p : Scalar.privateID m i then
    (if i∈xs then (a i p).choose else y) else y
  refine ⟨G,?_,(Promise.exactPrice _ _ _ _).mpr ⟨y,?_,?_⟩⟩
  · intro i p
    simp only [G,dite_eq_left p]
    split
    · exact (a i p).choose_spec
    exact u i p (by assumption)
  · intro h;exact False.elim (Nat.lt_irrefl 0 h.1)
  have t : Promise.exceptions m (Scalar.privateID m) G y ⊆ xs := by
    intro i h
    obtain ⟨p,_,v⟩ := Promise.listed.mp h
    exact Classical.byContradiction fun b => v (by simp [G,p,b])
  have d : (Promise.exceptions m (Scalar.privateID m) G y).Nodup :=
    List.Nodup.sublist List.filter_sublist List.nodup_range'
  exact Nat.le_trans (d.length_le_of_subset t) l

#print axioms relational
end AdaptiveCover
end Envelope
