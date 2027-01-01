import RestoreJoint
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

def used (is : List I) (obs : I → List X) (x : X) := x∈is.flatMap obs

def unit (is : List I) (obs : I → List X) (x : X) :=
  denominator (is.flatMap obs)/(is.flatMap obs).count x

def profile (is : List I) (obs : I → List X) (x : X) :=
  is.map (fun i => unit is obs x*(obs i).count x)

theorem scale (a : used is obs x) :
    unit is obs x*(is.flatMap obs).count x=denominator (is.flatMap obs) :=
  Nat.div_mul_cancel (divisor a)

theorem pos (a : used is obs x) : 0<unit is obs x := by
  have e := scale a
  have h := denomPos (is.flatMap obs)
  rw [← e] at h
  exact Nat.pos_of_mul_pos_right h

theorem profileEq (p : proportional is obs key) (a : used is obs x) (b : used is obs y)
    (e : key x=key y) : profile is obs x=profile is obs y := by
  apply List.map_congr_left
  intro i m
  apply Nat.eq_of_mul_eq_mul_right (List.count_pos_iff.mpr b)
  rw [Nat.mul_assoc,cross p m e,← Nat.mul_assoc, Nat.mul_right_comm,scale a,
    Nat.mul_right_comm (unit is obs y),scale b]

#print axioms profileEq
end Combined
end Posterior
end Occupancy
