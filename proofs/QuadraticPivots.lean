import QuadraticLift
namespace Multilinear
namespace Quadratic
open Influence Cut
variable {i j n k d p q r : Nat} {f g : Signal} {x s : Word}

def pivots (M : Mat) : List Word → List Word → Prop
  | [],_ => True
  | _::_,[] => False
  | x::xs,y::ys => M x y≠0 ∧ (∀ z∈ys, M x z=0) ∧ pivots M xs ys

theorem triangular {M : Mat} {xs ys : List Word} (h : pivots M xs ys)
    (u : ∀ x∈xs, x.length=p) (v : ∀ y∈ys, y.length=q)
    (c : Staircase.cost (cube p) (cube q) M k) : xs.length≤k := by
  obtain ⟨fs,l,w⟩ := c
  refine Nat.le_trans ?_ l
  clear l
  have a : ∀ y∈ys, ∃ g, Shared.Profiles.Linear.Span fs g ∧ ∀ x∈xs, g x=M x y := by
    intro y e
    obtain ⟨g,r,t⟩ := w y (member.mpr (v _ e))
    exact ⟨g,r,fun x m => t _ (member.mpr (u _ m))⟩
  clear u v w
  induction xs generalizing ys fs with
  | nil => simp
  | cons x xs ih =>
    cases ys with
    | nil => exact False.elim h
    | cons y ys =>
      rw [pivots] at h
      obtain ⟨g,r,t⟩ := a y (by simp)
      obtain ⟨gs,d,z⟩ := Shared.Profiles.Linear.drop r
        (show g x≠0 by rw [t x (by simp)];exact h.1)
      have s := ih (fs:=gs) h.2.2 (by
        intro b m
        obtain ⟨f,l,c⟩ := a b (by simp [m])
        exact ⟨f,z _ l (by rw [c x (by simp)];exact h.2.1 _ m),fun i j => c i (by simp [j])⟩)
      rw [List.length_cons]
      omega

#print axioms triangular
end Quadratic
end Multilinear
