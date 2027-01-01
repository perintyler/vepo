import RetryTree
namespace Envelope
namespace Retry
open Transcript PairOracle
variable {Q R α : Type} {k e m : Nat}

def Achievable (m : Nat) (f : Nat → Q → R) (P : Nat → Prop) (F : Nat → α)
    (e k : Nat) :=
  ∃ t, ∀ a ≤ m, P a → Robust (f a) (F a) t e k

theorem exact (m : Nat) (f : Nat → Q → R) (P : Nat → Prop) (F : Nat → α)
    (e k : Nat) :
    Achievable m f P F e k ↔ Can m f (Promise.Task P F (k-e)) := by
  constructor
  · rintro ⟨t,h⟩
    exact ⟨burn e t,fun a b v => first (h a b v)⟩
  rintro ⟨t,h⟩
  refine ⟨repeatAsk (F 0) k t,fun a b v => ?_⟩
  obtain ⟨r,l⟩ := h a b v
  rw [← r]
  exact retry _ _ _ _ _ l

def price (n e : Nat) := if n=0 then 0 else n+e

theorem optimal {P : Nat → Prop} {F : Nat → α} {y : α} (h : Promise.Largest m P F y)
    (e k : Nat) :
    Achievable m (Target.observe m) P F e k ↔
    price ((Promise.population m P - Promise.keep m P F y + 1)/2) e ≤ k := by
  rw [exact,Promise.formula h,price]
  split <;> omega

theorem constant (m : Nat) (f : Nat → Q → R) (P : Nat → Prop) (F : Nat → α)
    (e : Nat) (y : α) (h : ∀ a ≤ m, P a → F a=y) :
    Achievable m f P F e 0 :=
  ⟨.stop y,fun a b v => (h a b v).symm⟩

#print axioms exact
#print axioms optimal
end Retry
end Envelope
