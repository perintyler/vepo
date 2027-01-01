import SharpMix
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

def feasible (xs ys : List X) (a c : Y → Prop) (r d : Int) :=
  ∃ (Z : Type) (seeds : List Z) (π : Plan X Y Z), 0<seeds.length ∧
    eventual xs seeds π a ∧ eventual ys seeds π c ∧
    within xs seeds π r d ∧ within ys seeds π r d

theorem relax {s t : Int} (q : 0<t) (m : s*d≤r*t)
    (p : 0<d) (w : within xs seeds π s t) : within xs seeds π r d := by
  intro n
  have u : 0≤volume xs seeds n := Int.mul_nonneg (Int.natCast_nonneg _)
    (Int.pow_nonneg (Int.natCast_nonneg _))
  have := Int.mul_le_mul_of_nonneg_left (w n) (Int.le_of_lt p)
  have := Int.mul_le_mul_of_nonneg_right m u
  apply Int.le_of_mul_le_mul_left _ q
  grind

theorem sharp (e : ys.length=zs.length) (l : 0<(xs++ys).length)
    (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y) (v : ∀ x∈zs, tag x=some z)
    (o : ∀ w, a w → c w → False) (p : a y) (q : c z) (m : 0<d) :
    feasible (xs++ys) (xs++zs) a c r d ↔ ((xs++ys).length:Int)*d≤3*ys.length*r := by
  constructor
  · rintro ⟨_,_,_,s,g,k,w,_⟩
    exact uncapped e l s o g k m w
  intro i
  have f : 0<ys.length := by
    apply Classical.byContradiction
    intro g
    rw [show ys.length=0 by omega,Int.natCast_zero,Int.mul_zero,Int.zero_mul] at i
    exact Int.not_le.mpr (Int.mul_pos (by omega) m) i
  have b := realize (a:=y) (b:=z) h u p f
    (by simp [delivered,p,show ¬a z from fun t => o _ t q])
  have k := realize (a:=y) (b:=z) h v q (by omega)
    (by simp [delivered,q,show ¬c y from fun t => o _ p t])
  have j : (xs++zs).length=(xs++ys).length := by simp [e]
  refine ⟨_,mix y z,plan tag,by simp [mix],b.1,k.1,relax (by omega) ?_ m b.2,relax (by omega) ?_ m k.2⟩
  · rwa [Int.mul_comm r]
  rw [j,← e,Int.mul_comm r]
  exact i

#print axioms sharp
end Sharp

end Stop
end Marginal
end Occupancy
