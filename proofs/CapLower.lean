import CapNecessary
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

namespace Cap
variable {f g : Int}

theorem lower (e : ys.length=zs.length) (l : 0<(xs++ys).length)
    (o : ∀ x, a x → c x → False) (m : 0<d) (q : 0<g)
    (w : joint (xs++ys) (xs++zs) a c n f g r d) :
    g*(xs.length:Int)^n≤2*f*((xs++ys).length:Int)^n ∧
    d*(g-2*f)*(xs++ys).length≤g*ys.length*r := by
  obtain ⟨Z,s,π,p,⟨i,j⟩,⟨k,_⟩⟩ := w
  have b : volume (xs++zs) s n=volume (xs++ys) s n := by simp [volume,e]
  rw [b] at k
  have a0 : 0<((xs++ys).length:Int) := by omega
  have t := budgetLower a0 (Int.mul_pos (Int.natCast_pos.mpr p) (Int.pow_pos a0 (m:=n)))
    (Int.natCast_nonneg ys.length) m q i k (horizon xs ys zs e o s π n) j
  refine ⟨?_,t⟩
  have h : ∀ x, accepts a x → accepts c x → False := by
    rintro _ ⟨y,rfl,u⟩ ⟨z,eq,v⟩
    cases eq
    exact o _ u v
  have u := coupling xs ys zs n s (simulate π) _ _ h
  rw [misses,misses,b] at u
  have := Int.mul_le_mul_of_nonneg_left u (Int.le_of_lt q)
  unfold volume at *
  apply Int.le_of_mul_le_mul_left (a:=(s.length:Int)) _ (by omega)
  grind

#print axioms lower
end Cap
end Sharp

end Stop
end Marginal
end Occupancy
