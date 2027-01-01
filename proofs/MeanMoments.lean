import MeanSquare
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

theorem count (xs : List X) (n : Nat) :
    ((draws xs n).length:Int)=(xs.length:Int)^n := by
  have h := population xs n
  rwa [constant,Int.mul_one] at h

theorem moments (h : add xs w=0) (n : Nat) :
    (xs.length:Int)*add (draws xs n) (fun l => add l w*add l w)=
      (n:Int)*((xs.length:Int)^n)*add xs (sq w) := by
  induction n with
  | zero => simp [draws,add]
  | succ n ih =>
    rw [factor]
    simp only [add]
    rw [exchange xs (draws xs n) (fun x l => (w x+add l w)*(w x+add l w))]
    simp only [translated h,addBoth,constant,count,multiply]
    rw [Int.pow_succ,Int.natCast_succ]
    have e := congrArg (fun z => (xs.length:Int)*z) ih
    grind

theorem exactMoment (p : 0<(xs.length:Int)) (n : Nat) (w : X → Int) :
    add (draws xs n) (fun l => add l (center xs w)*add l (center xs w)) =
    (n:Int)*(xs.length:Int)^n*((xs.length:Int)*add xs (sq w)-add xs w*add xs w) := by
  have e := moments (zero xs w) n
  rw [square] at e
  apply Int.eq_of_mul_eq_mul_left (Int.ne_of_gt p)
  rw [e]
  ac_rfl

#print axioms exactMoment
end Mean
end Marginal
end Occupancy
