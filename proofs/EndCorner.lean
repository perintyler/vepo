import Std
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

def Feasible (R : X → Nat → Nat → Prop) (a b : Nat) (x : X) :=
  ∃ i j, i≤a ∧ j≤b ∧ R x i j

def Point (R : X → Nat → Nat → Prop) (x : X) (a b : Nat) :=
  R x a b ∧ ∀ i j, i≤a → j≤b → R x i j → i=a ∧ j=b

def Cross (R : X → Nat → Nat → Prop) (a b : Nat) (x : X) :=
  Feasible R a (b+1) x ∧ Feasible R (a+1) b x ∧ ¬Feasible R a b x

theorem relax (h : Feasible R i j x) (u : i≤a) (v : j≤b) : Feasible R a b x := by
  obtain ⟨s,t,m,n,r⟩ := h
  exact ⟨s,t,by omega,by omega,r⟩

theorem corner :
    Point R x (a+1) (b+1) ↔ Feasible R (a+1) (b+1) x ∧
      ¬Feasible R a (b+1) x ∧ ¬Feasible R (a+1) b x := by
  constructor
  · rintro ⟨p,h⟩
    refine ⟨⟨_,_,Nat.le_refl _,Nat.le_refl _,p⟩,?_,?_⟩
    · rintro ⟨i,j,u,v,m⟩
      have := h i j (by omega) v m
      omega
    rintro ⟨i,j,u,v,m⟩
    have := h i j u (by omega) m
    omega
  rintro ⟨⟨i,j,u,v,h⟩,l,r⟩
  have e (i j) (u : i≤a+1) (v : j≤b+1) (h : R x i j) : i=a+1 ∧ j=b+1 := by
    have p : ¬i≤a := fun q => l ⟨_,_,q,v,h⟩
    have q : ¬j≤b := fun t => r ⟨_,_,u,t,h⟩
    omega
  obtain ⟨rfl,rfl⟩ := e i j u v h
  exact ⟨h,e⟩

#print axioms corner
end EndTrim
