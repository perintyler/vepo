import TransitionScale
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

theorem levelPos (t : 64≤T) : 0<level T b := by
  have h := (floor (b:=b) t).1
  unfold level
  omega

theorem smallBudget (t : 64≤T) (l : level T b<T) :
    12*(hi T b-lo T 4 b)*(hi T b-lo T 4 b) ≤
      ((48*level T b:Nat):Int)*(lo T 4 b*hi T b) := by
  have q : lo T 4 b≤hi T b := falls (show 1≤4 by decide)
  have p : 0<lo T 4 b := Int.pow_pos (by omega)
  have e : level T b=(hi T b/lo T 4 b).toNat := by unfold level at *;omega
  have a := (floor (b:=b) t).2.2
  rw [← e] at a
  have m := levelPos (b:=b) t
  have u := Int.mul_le_mul_of_nonneg_right
    (show (level T b:Int)+1≤2*(level T b:Int) by omega) (Int.le_of_lt p)
  have y : hi T b≤2*(level T b:Int)*lo T 4 b := by omega
  have z := Int.mul_le_mul_of_nonneg_right y (show 0≤hi T b by omega)
  have d := Mean.squareOrder (show 0≤hi T b-lo T 4 b by omega)
    (show hi T b-lo T 4 b≤hi T b by omega)
  have j := Int.mul_nonneg (Int.natCast_nonneg (level T b)) (Int.mul_nonneg (Int.le_of_lt p) (show 0≤hi T b by omega))
  rw [Int.natCast_mul,show ((48:Nat):Int)=48 from rfl]
  grind

theorem scaleUpper [DecidableEq X] (t : 64≤xs.length) (u : Bounded xs 4) (b : Nat) :
    let n := 48*level xs.length b
    succeeds (report xs) n [()] (Mean.estimate xs.length b n) (gain xs b) := by
  intro n
  have m := levelPos (b:=b) t
  have p : 0<n := by unfold n;omega
  by_cases h : level xs.length b<xs.length
  · exact Mean.Ratio.upper u (by omega) p (smallBudget t h)
  exact Mean.upper (by omega) p b (by unfold n;omega)

#print axioms scaleUpper
end Transition
end Marginal
end Occupancy
