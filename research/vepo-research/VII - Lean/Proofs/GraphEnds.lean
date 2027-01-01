import GraphAllowed
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

def valid (m g : Nat) (G : Nat → Nat → Prop) (x : Nat) :=
  allowed m g G x ∧ allowed m g G (stop m g-x)

theorem reflect (h : i<m) : stop m g-other m g i=anchor m g i := by
  have := band (g:=g) h
  unfold other stop
  omega

theorem validLaw (x0 : 0<x) (xq : x<stop m g) :
    valid m g G x ↔ (∃ i<m, x=anchor m g i) ∨ (∃ i<m, x=other m g i) := by
  constructor
  · rintro ⟨y,z⟩
    rcases y with e|h|h|⟨i,j,u,v,_,e⟩
    · omega
    · exact Or.inl h
    · exact Or.inr h
    have := rangeLaw z
    have := tiny (g:=g) u v
    unfold stop at *
    omega
  rintro (⟨i,h,rfl⟩|⟨i,h,rfl⟩)
  · exact ⟨Or.inr (Or.inl ⟨_,h,rfl⟩),Or.inr (Or.inr (Or.inl ⟨_,h,rfl⟩))⟩
  exact ⟨Or.inr (Or.inr (Or.inl ⟨_,h,rfl⟩)),Or.inr (Or.inl ⟨_,h,reflect h⟩)⟩

theorem separated (h : i<m) (y : j<m) :
    anchor m g i<other m g j ∧ ¬allowed m g G (other m g j-anchor m g i) := by
  have := band (g:=g) h
  have := otherBand (g:=g) y
  constructor
  · omega
  intro c
  have := rangeLaw c
  unfold stop at this
  omega

#print axioms validLaw
end Graph
end Layers
end EndTrim
