import TagLeftCount
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

def view (R : X → Nat → Nat → Prop) (x : X) (d p q a b : Nat) :=
  enabled p q (tag R x d a b 0) (tag R x d a b 1) (tag R x d a b 2)

theorem viewLaw : view R x d p q i j l ↔ ∃ a b, a≤1 ∧ b≤1 ∧
    Below l (front p q a b) ∧ tag R x d i j (a+b) := by
  unfold view enabled active
  constructor
  · rintro (⟨h,t⟩|⟨h,t⟩|⟨h,t⟩|⟨h,t⟩)
    · exact ⟨0,0,by decide,by decide,h,t⟩
    · exact ⟨0,1,by decide,by decide,h,t⟩
    · exact ⟨1,0,by decide,by decide,h,t⟩
    exact ⟨1,1,by decide,by decide,h,t⟩
  rintro ⟨a,b,u,v,h,t⟩
  have : a=0 ∨ a=1 := by omega
  have z : b=0 ∨ b=1 := by omega
  rcases this with rfl|rfl <;> rcases z with rfl|rfl <;> simp at t <;> simp [h,t]

theorem fitLaw (t : 0<d) : fit R x d p q r l m ↔
    Below m (back r 0) ∧ view R x d p q 0 (d-1) l ∨
    Below m (back r 1) ∧ view R x d p q 1 d l := by
  rw [viewLaw,viewLaw]
  constructor
  · rintro ⟨a,b,f,y,z,u,v,h,o⟩
    have : f=0 ∨ f=1 := by omega
    rcases this with rfl|rfl
    · rw [Nat.zero_add] at o
      exact Or.inl ⟨h,a,b,y,z,v,o⟩
    rw [show 1+(d-1)=d by omega] at o
    exact Or.inr ⟨h,a,b,y,z,v,o⟩
  rintro (⟨h,a,b,y,z,v,o⟩|⟨h,a,b,y,z,v,o⟩)
  · exact ⟨a,b,0,y,z,by decide,v,h,by rw [Nat.zero_add];exact o⟩
  exact ⟨a,b,1,y,z,by decide,v,h,by rw [show 1+(d-1)=d by omega];exact o⟩

theorem viewFull : view R x d p q 0 d l ↔
    view R x d p q 0 (d-1) l ∨ view R x d p q 1 d l := by
  simp only [viewLaw,tag]
  constructor
  · rintro ⟨a,b,u,v,w,i,j,m,n,h,y,g⟩
    by_cases s : j=0
    · exact Or.inl ⟨a,b,u,v,w,i,j,m,n,h,by omega,g⟩
    exact Or.inr ⟨a,b,u,v,w,i,j,m,n,by omega,y,g⟩
  rintro (⟨a,b,u,v,w,i,j,m,n,h,y,g⟩|⟨a,b,u,v,w,i,j,m,n,h,y,g⟩) <;>
    exact ⟨a,b,u,v,w,i,j,m,n,by omega,by omega,g⟩

#print axioms fitLaw
end Tags
end EndTrim
