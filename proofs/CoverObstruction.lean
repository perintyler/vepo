import CoverVertex
namespace Envelope
namespace AdaptiveCover
open Transcript PairOracle Conflicts
variable {Q R X I : Type} {m k e : Nat} {P : I → Nat → Prop} {F : I → Nat → X}

def other (i y : Nat) := Scalar.privateID 3 y ∧ y≠i

theorem pairwise : ∀ i, Scalar.privateID 3 i → ∀ j, Scalar.privateID 3 j →
    ∃ y, other i y ∧ other j y := by
  intro i p j q
  unfold other Scalar.privateID at *
  by_cases u : 1≠i ∧ 1≠j
  · exact ⟨1,by omega⟩
  by_cases v : 2≠i ∧ 2≠j
  · exact ⟨2,by omega⟩
  exact ⟨3,by omega⟩

theorem obstruction (e k : Nat) :
    Solve 3 (Target.observe 3) other e k ↔ e+1≤k := by
  rw [relational]
  constructor
  · rintro ⟨_,y,xs,l,t⟩
    apply Nat.le_of_not_gt
    intro h
    have z : xs=[] := List.eq_nil_of_length_eq_zero (by omega)
    subst xs
    have p := (t 1 ⟨by decide,by decide⟩ (by simp)).1
    exact (t y p (by simp)).2 rfl
  intro h
  exact ⟨fun i p => by obtain ⟨y,a,_⟩ := pairwise i p i p;exact ⟨y,a⟩,
    1,[1],by simp;omega,fun i _ p => ⟨⟨by decide,by decide⟩,by simp at p;omega⟩⟩

#print axioms pairwise
#print axioms obstruction
end AdaptiveCover
end Envelope
