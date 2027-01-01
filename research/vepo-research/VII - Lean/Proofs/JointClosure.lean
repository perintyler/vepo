import JointTransport
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

open Restore
variable {D : Nat} {other : X → Z}

def allowed (is : List I) (obs : I → List X) (code : X → C) (D : Nat) (key : X → K) :=
  refines is obs key code ∧ reconstruct is obs key D

def top (is : List I) (obs : I → List X) (code : X → C) (D : Nat) (key : X → K) :=
  ∀ (Z : Type) (other : X → Z), allowed is obs code D other → refines is obs other key

def closed (is : List I) (obs : I → List X) (code : X → C) (D : Nat) (x y : X) :=
  ∀ (Z : Type) (upper : X → Z), top is obs code D upper → upper x=upper y

def best (is : List I) (obs : I → List X) (code : X → C) (D : Nat) :=
  ∃ (K : Type) (key : X → K), allowed is obs code D key ∧ top is obs code D key

omit [DecidableEq X] in
theorem closure : top is obs code D (closed is obs code D) := by
  intro Z other h x a y b e
  funext z
  apply propext
  constructor
  · exact fun v A f p => (p Z other h x a y b e).symm.trans (v A f p)
  exact fun v A f p => (p Z other h x a y b e).trans (v A f p)

omit [DecidableEq X] in
theorem below (h : top is obs code D key) : refines is obs (closed is obs code D) key := by
  intro x _ y _ e
  have v : closed is obs code D x y := by rw [e]; exact fun _ _ _ => rfl
  exact v K key h

theorem topLaw (q : 0<D) : best is obs code D ↔
    reconstruct is obs (closed is obs code D) D := by
  constructor
  · rintro ⟨K,key,h,t⟩
    exact transport q (closure K key h) (below t) h.2
  intro h
  have t : top is obs code D code := fun _ _ p => p.1
  exact ⟨_,_,⟨below t,h⟩,closure⟩

#print axioms topLaw
end Combined
end Posterior
end Occupancy
