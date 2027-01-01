import MeanTail
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

theorem tailSum (v : 0<(xs.length:Int)) (p : 0<n) (u : 0≤add xs w) :
    ((n:Int)*add xs w)*((n:Int)*add xs w)*
      add (draws xs n) (fun l => error (quarter (add xs w)) (sample xs.length n w l)) ≤
    16*((n:Int)*(xs.length:Int)^n*((xs.length:Int)*add xs (sq w)-add xs w*add xs w)) := by
  rw [← exactMoment v,← multiply (draws xs n),← multiply (draws xs n) _ 16]
  exact weaker (fun _ m => tail m p u)

theorem chebyshev {s t q y f : Int} (p : 0<(n:Int)) (u : 0<s) (l : 0≤y)
    (h : ((n:Int)*s)*((n:Int)*s)*f≤16*((n:Int)*y*(t*q-s*s)))
    (b : 48*(t*q-s*s)≤(n:Int)*(s*s)) : 3*f≤y := by
  have m := Int.mul_le_mul_of_nonneg_left b (Int.mul_nonneg (Int.le_of_lt p) l)
  have v := Int.mul_pos p u
  apply Int.le_of_mul_le_mul_left (a:=((n:Int)*s)*((n:Int)*s)) _ (Int.mul_pos v v)
  grind

theorem zeroWeight (p : ∀ x, 0≤w x) (u : add xs w=0)
    (m : ys∈draws xs n) : add ys w=0 := by
  have e (x : X) (h : x∈xs) : w x≤add xs w := by
    clear u m
    induction xs with
    | nil => cases h
    | cons y xs ih =>
      rw [add]
      rcases List.mem_cons.mp h with rfl|t
      · exact Int.le_add_of_nonneg_right (positive _ p)
      have := ih t
      have := p y
      omega
  have z (x : X) (h : x∈ys) : w x=0 := by
    have := e x (occurs m h)
    have := p x
    omega
  rw [addExt z,constant,Int.mul_zero]

#print axioms tailSum
#print axioms chebyshev
end Mean
end Marginal
end Occupancy
