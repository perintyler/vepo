import MarginalCoupling
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

theorem power {a c : Int} (l : 0≤a) (h : a≤c) (n : Nat) : a^n≤c^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Int.pow_succ,Int.pow_succ]
    exact Int.le_trans (Int.mul_le_mul_of_nonneg_right ih l)
      (Int.mul_le_mul_of_nonneg_left h (Int.pow_nonneg (Int.le_trans l h)))

theorem bernoulli {t s : Int} (a : 0≤s) (u : s≤t) (n : Nat) :
    t*(t^n-s^n)≤(n:Int)*(t-s)*t^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    have z : 0≤t := by omega
    have p := Int.mul_le_mul_of_nonneg_right ih z
    have q := Int.mul_le_mul_of_nonneg_left (power a u n)
      (Int.mul_nonneg z (show 0≤t-s by omega))
    rw [Int.pow_succ,Int.pow_succ,Int.natCast_succ]
    grind

theorem third {t s : Int} (a : 0≤s) (u : s≤t) (w : 0<t)
    (h : 3*s^n≤2*t^n) : t≤3*(n:Int)*(t-s) := by
  apply Int.le_of_mul_le_mul_right (a:=t^n) _ (Int.pow_pos w)
  have p := Int.mul_le_mul_of_nonneg_left h (Int.le_of_lt w)
  have q := bernoulli a u n
  grind

#print axioms third
end Marginal
end Occupancy
