import CapDecision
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

theorem coincide [DecidableEq X] (h : balanced xs ys) (e : xs.length=ys.length)
    (l : 0<xs.length) (p : a y) (q : c z) (w : 0≤r) (m : 0<d) :
    joint xs ys a c n 1 3 r d ↔ solves xs ys a c n 1 3 ∧ feasible xs ys a c r d := by
  rw [criterion h e l p q w m (by decide) (by decide),
    fixedDecision h e p q (by decide) (by decide), decision h e l p q w m]
  rw [show (3:Int)-2*1=1 by decide,Int.mul_one d,Int.mul_comm d]
  exact or_and_left

theorem marginalCap [DecidableEq X] (e : xs.length=ys.length) (l : 0<xs.length)
    (b n : Nat) (w : 0≤r) (m : 0<d) (v : 0≤f) (i : 2*f<g) :
    joint (report xs) (report ys) (quarter (gain xs b)) (quarter (gain ys b)) n f g r d ↔
      intersects (gain xs b) (gain ys b) ∨
      g*((overlap (report xs) (report ys)).length:Int)^n≤2*f*(xs.length:Int)^n ∧
      d*(g-2*f)*xs.length≤g*(privatePart (report xs) (report ys)).length*r := by
  rw [criterion (y:=(gain xs b,1)) (z:=(gain ys b,1)) (reportLaw xs ys)
    (by simp [reportLength,e]) (by rwa [reportLength])
    (by have := nonneg xs b;simp [quarter];omega)
    (by have := nonneg ys b;simp [quarter];omega) w m v i,
    reportLength,compatible (nonneg xs b) (nonneg ys b)]

#print axioms coincide
#print axioms marginalCap
end Cap
end Sharp

end Stop
end Marginal
end Occupancy
