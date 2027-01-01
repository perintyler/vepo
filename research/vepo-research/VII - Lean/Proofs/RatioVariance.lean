import MeanReport
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

namespace Ratio
variable {a c t s q : Int}

theorem interval (h : ∀ x∈xs, a≤w x ∧ w x≤c) :
    add xs (sq w)≤(a+c)*add xs w-(xs.length:Int)*(a*c) := by
  rw [← multiply,← constant,← addSub]
  apply weaker
  intro x m
  obtain ⟨l,u⟩ := h x m
  have := Int.mul_nonneg (show 0≤w x-a by omega) (show 0≤c-w x by omega)
  unfold sq
  grind

theorem kantorovich (l : 0<a) (u : 0<c) (v : 0≤t) (h : q≤(a+c)*s-t*(a*c)) :
    4*(a*c)*(t*q-s*s)≤(c-a)*(c-a)*(s*s) := by
  let y := (a+c)*s-2*a*c*t
  have e : 0≤y*y := by
    by_cases m : 0≤y
    · exact Int.mul_nonneg m m
    exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  have m := Int.mul_le_mul_of_nonneg_left h (Int.mul_nonneg (Int.le_of_lt (Int.mul_pos l u)) v)
  unfold y at e
  grind

#print axioms kantorovich
end Ratio
end Mean
end Marginal
end Occupancy
