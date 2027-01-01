import EndTags
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

def alone (R : X → Nat → Nat → Prop) (x : X) (a : Nat) :=
  R x (a+1) 0 ∧ ¬∃ i j, 0<i ∧ i≤a ∧ R x i j

theorem rootRule (e : ∀ i j, R x i j → i+j≤a+1) (b : Nat) :
    outside R x (a+1) 0 b ↔ (∃ j, j≤b ∧ R x 0 j) ∧ R x (a+1) 0 ∧
      ¬∃ i j, 0<i ∧ i≤a ∧ j≤b ∧ R x i j := by
  unfold outside
  simp only [Nat.zero_le,true_and,Nat.lt_succ_iff]
  constructor
  · rintro ⟨l,⟨j,h,r⟩,t⟩
    have := e _ _ r
    rw [show j=0 by omega] at r
    exact ⟨l,r,t⟩
  rintro ⟨l,r,t⟩
  exact ⟨l,⟨0,by omega,r⟩,t⟩

theorem canonical (e : ∀ i j, R x i j → i+j≤a+1) (b : Nat)
    (l : a≤b) :
    outside R x (a+1) 0 b ↔ (∃ j, j≤b ∧ R x 0 j) ∧ alone R x a := by
  rw [rootRule e b]
  refine and_congr_right fun _ => and_congr_right fun _ => not_congr ?_
  constructor
  · rintro ⟨i,j,m,n,_,p⟩
    exact ⟨_,_,m,n,p⟩
  rintro ⟨i,j,m,n,p⟩
  have := e _ _ p
  exact ⟨_,_,m,n,by omega,p⟩

theorem isolate (e : ∀ i j, R x i j → i+j≤a+1) :
    num (outside R x (a+1) 0 (a+1))-num (outside R x (a+1) 0 a)-
      num (outside R x (a+1) 1 (a+1))=num (Both R a a x) := by
  have z : ¬outside R x (a+1) 1 (a+1) := by
    rintro ⟨_,⟨j,h,_,p⟩,_⟩
    have := e _ _ p
    omega
  have c : (∃ j, j≤a+1 ∧ R x 0 j) ↔ R x 0 (a+1) ∨ (∃ j, j≤a ∧ R x 0 j) := by
    constructor
    · rintro ⟨j,h,p⟩
      by_cases m : j=a+1
      · exact Or.inl (m ▸ p)
      exact Or.inr ⟨_,by omega,p⟩
    rintro (p|⟨j,h,p⟩)
    · exact ⟨_,by omega,p⟩
    exact ⟨_,by omega,p⟩
  have f : Both R a a x ↔ R x 0 (a+1) ∧ alone R x a ∧ ¬∃ j, j≤a ∧ R x 0 j := by
    constructor
    · rintro ⟨l,r,h⟩
      refine ⟨l,⟨r,?_⟩,?_⟩
      · rintro ⟨i,j,m,n,p⟩
        have := e _ _ p
        exact h ⟨_,_,n,by omega,p⟩
      rintro ⟨j,m,p⟩
      exact h ⟨_,_,by omega,m,p⟩
    rintro ⟨l,⟨r,h⟩,y⟩
    refine ⟨l,r,?_⟩
    rintro ⟨i,j,m,n,p⟩
    by_cases s : i=0
    · exact y ⟨_,n,s ▸ p⟩
    exact h ⟨_,_,by omega,m,p⟩
  rw [canonical e _ (by omega),canonical e _ (by omega),c,f]
  by_cases s : (∃ j, j≤a ∧ R x 0 j) <;> by_cases t : alone R x a <;>
    simp [num,z,s,t]

#print axioms isolate
end Tags
end EndTrim
