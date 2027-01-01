import MeanBound
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

noncomputable def accurate (xs : List X) (w : X → Int) (n : Nat) :=
  3*add (draws xs n) (fun l => error (quarter (add xs w)) (sample xs.length n w l))
    ≤ (xs.length:Int)^n

theorem varianceLaw (v : 0<xs.length) (p : 0<n) (u : ∀ x, 0≤w x)
    (b : 48*((xs.length:Int)*add xs (sq w)-add xs w*add xs w)≤(n:Int)*(add xs w*add xs w)) :
    accurate xs w n := by
  have j : 0≤(xs.length:Int)^n := Int.pow_nonneg (by omega)
  have a := positive xs u
  by_cases h : add xs w=0
  · have e (ys) (m : ys∈draws xs n) :
        error (quarter (add xs w)) (sample xs.length n w ys)=0 := by
      unfold error
      apply ite_eq_left
      simp [quarter,sample,zeroWeight u h m,h,p]
    unfold accurate
    rw [addExt e,constant,Int.mul_zero,Int.mul_zero]
    exact j
  exact chebyshev (by omega) (by omega) j (tailSum (by omega) p a) b

theorem squareLimit (xs : List X) (w : X → Int) (u : ∀ x, 0≤w x) :
    add xs (sq w)≤add xs w*add xs w := by
  induction xs with
  | nil => simp [add]
  | cons x xs ih =>
    rw [add,add]
    have := Int.mul_nonneg (u x) (positive xs u)
    unfold sq at *
    grind

theorem guarantee (v : 0<xs.length) (p : 0<n) (u : ∀ x, 0≤w x)
    (b : 48*(xs.length-1)≤n) : accurate xs w n := by
  apply varianceLaw v p u
  have a := Int.mul_le_mul_of_nonneg_left (squareLimit xs w u) (Int.natCast_nonneg xs.length)
  have l := positive xs u
  have j := Int.mul_le_mul_of_nonneg_right
    (show 48*((xs.length:Int)-1)≤n by omega) (Int.mul_nonneg l l)
  grind

#print axioms varianceLaw
#print axioms guarantee
end Mean
end Marginal
end Occupancy
