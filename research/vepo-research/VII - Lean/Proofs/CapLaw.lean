import CapLower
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

theorem jointLaw (e : ys.length=zs.length) (l : 0<(xs++ys).length)
    (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y) (v : ∀ x∈zs, tag x=some z)
    (o : ∀ x, a x → c x → False) (p : a y) (q : c z)
    (m : 0<d) (w : 0≤f) (i : 2*f<g) :
    joint (xs++ys) (xs++zs) a c n f g r d ↔
    g*(xs.length:Int)^n≤2*f*((xs++ys).length:Int)^n ∧
    d*(g-2*f)*(xs++ys).length≤g*ys.length*r := by
  refine ⟨lower e l o m (by omega),?_⟩
  rintro ⟨s,t⟩
  have b : 0<ys.length := by
    apply Classical.byContradiction
    intro j
    rw [show ys.length=0 by omega,Int.natCast_zero,Int.mul_zero,Int.zero_mul] at t
    exact Int.not_le.mpr (Int.mul_pos (Int.mul_pos m (by omega)) (by omega)) t
  let T := ((xs++ys).length:Int)
  let A := (2*f*T^n-g*(xs.length:Int)^n).toNat
  let B := ((g-2*f)*T^n).toNat
  have a0 : (A:Int)=2*f*T^n-g*(xs.length:Int)^n := Int.toNat_of_nonneg (by unfold T;omega)
  have b0 : 0<(g-2*f)*T^n := Int.mul_pos (by omega) (Int.pow_pos (by unfold T;omega))
  have b1 : (B:Int)=(g-2*f)*T^n := Int.toNat_of_nonneg (Int.le_of_lt b0)
  have k : (xs++zs).length=(xs++ys).length := by simp [e]
  refine ⟨_,block y z A B,play tag n,?_,?_,?_⟩
  · simp only [block,List.length_append,List.length_replicate];omega
  · exact attain h u p (by simp [error,p,show ¬a z from fun j => o _ j q])
      a0 b1 (by omega) b t
  exact attain h v q (by simp [error,q,show ¬c y from fun j => o _ p j])
    (by rw [k];exact a0) (by rw [k];exact b1) (by omega) (by omega)
    (by rw [k,← e];exact t)

#print axioms jointLaw
end Cap
end Sharp

end Stop
end Marginal
end Occupancy
