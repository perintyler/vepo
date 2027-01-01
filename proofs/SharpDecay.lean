import SharpCost
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Sharp
variable {tag : X → Option Y} {y z : Y}

theorem geometric {s t : Int} (q : 0≤s) (h : s<t) (n : Nat) :
    (t+n)*s^n≤t*t^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    have u := Int.mul_le_mul_of_nonneg_left (show s+1≤t by omega)
      (show 0≤t+n by omega)
    have l : (t+n+1)*s≤(t+n)*t := by grind
    have a := Int.mul_le_mul_of_nonneg_right l (Int.pow_nonneg q (m:=n))
    have b := Int.mul_le_mul_of_nonneg_right ih (show 0≤t by omega)
    rw [Int.natCast_succ,Int.pow_succ,Int.pow_succ]
    grind

theorem cutoff {s t j : Int} (q : 0≤s) (h : s<t) (n : Nat) (e : (j*t).toNat≤n) :
    j*s^n≤t^n := by
  apply Int.le_of_mul_le_mul_left (a:=t) _ (by omega)
  have := Int.mul_le_mul_of_nonneg_right (show j*t≤t+n by omega) (Int.pow_nonneg q (m:=n))
  have := geometric q h n
  grind

#print axioms cutoff
end Sharp

end Stop
end Marginal
end Occupancy
