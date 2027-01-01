import EndCount
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

theorem noHits {p : X → Prop} {xs : List X} :
    hits xs p=0 ↔ ∀ x∈xs, ¬p x := by
  simp [hits,List.filter_eq_nil_iff]

theorem weakest (R : X → Nat → Nat → Prop) (xs : List X) (a b : Nat) :
    change R xs a b=hits xs (Cross R a b) ↔ ∀ x∈xs, ¬Point R x (a+1) (b+1) := by
  rw [identity,← noHits (p:=fun x => Point R x (a+1) (b+1))]
  omega

def Both (R : X → Nat → Nat → Prop) (a b : Nat) (x : X) :=
  R x 0 (b+1) ∧ R x (a+1) 0 ∧ ¬Feasible R a b x

theorem extremes (h : ∀ x i j, R x i j → i+j≤min (a+1) (b+1)) :
    Cross R a b=Both R a b := by
  funext x
  apply propext
  constructor
  · rintro ⟨⟨i,j,m,n,p⟩,⟨k,l,u,v,q⟩,r⟩
    have z : ¬j≤b := fun t => r ⟨_,_,m,t,p⟩
    have w : ¬k≤a := fun t => r ⟨_,_,t,v,q⟩
    have := h x i j p
    have := h x k l q
    rw [show i=0 by omega,show j=b+1 by omega] at p
    rw [show k=a+1 by omega,show l=0 by omega] at q
    exact ⟨p,q,r⟩
  rintro ⟨p,q,r⟩
  exact ⟨⟨_,_,Nat.zero_le _,Nat.le_refl _,p⟩,⟨_,_,Nat.le_refl _,Nat.zero_le _,q⟩,r⟩

theorem full (xs : List X) (h : ∀ x i j, R x i j → i+j≤min (a+1) (b+1)) :
    change R xs a b=hits xs (Both R a b) := by
  rw [← extremes h,weakest]
  intro x _ e
  have := h _ _ _ e.1
  omega

#print axioms weakest
#print axioms full
end EndTrim
