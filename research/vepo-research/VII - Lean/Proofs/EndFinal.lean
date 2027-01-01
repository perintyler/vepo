import EndIsolate
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

noncomputable def test (R : X → Nat → Nat → Prop) (x : X) (d l r : Nat) :=
  extract (tag R x d l r 0) (tag R x d l r 1) (tag R x d l r 2)

noncomputable def value (R : X → Nat → Nat → Prop) (d : Nat) (x : X) :=
  test R x d 0 d - test R x d 0 (d-1) - test R x d 1 d

theorem valueLaw (t : 3≤a+1) (e : ∀ i j, R x i j → i+j≤a+1) :
    value R (a+1) x=num (Both R a a x) := by
  unfold value test
  rw [tagRule t,tagRule t,tagRule t]
  exact isolate e

theorem sumLaw (t : 3≤a+1) (e : ∀ x i j, R x i j → i+j≤a+1) (xs : List X) :
    (xs.map (value R (a+1))).sum=hits xs (Both R a a) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [List.map_cons,List.sum_cons,valueLaw t (e x),ih,step,Int.add_comm]
    rfl

theorem projection (ms : Word) (t : 3≤a+1) :
    ((outputs ms (a+1) (a+1) (a+1)).map
      (value (explain ms (a+1) (a+1) (a+1)) (a+1))).sum=signed ms a a (a+1) := by
  rw [bothEnds (by omega)]
  apply sumLaw t
  rintro w i j ⟨k,v,p,_,_⟩
  omega

#print axioms projection
end Tags
end EndTrim
