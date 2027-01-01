import PairThreshold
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

theorem thirds [DecidableEq X] {u v : Int}
    (h : balanced xs ys) (e : xs.length=ys.length) (p : 0≤u) (q : 0≤v) :
    (∃ (Z : Type) (seeds : List Z) (f : List X → Z → Int × Int), 0<seeds.length ∧
      succeeds xs n seeds f u ∧ succeeds ys n seeds f v) ↔
    intersects u v ∨ 3*((overlap xs ys).length:Int)^n≤2*(xs.length:Int)^n := by
  have t := fixedDecision (n:=n) (r:=1) (d:=3) (a:=quarter u) (c:=quarter v)
    (y:=(u,1)) (z:=(v,1)) h e (by simp [quarter];omega) (by simp [quarter];omega)
    (by decide) (by decide)
  rw [compatible p q] at t
  simpa only [solves,succeeds,volume,Int.one_mul,Int.mul_one] using t

variable [DecidableEq X]

theorem fixedIndexed (e : xs.length=ys.length) (b n : Nat) :
    (∃ (Z : Type) (seeds : List Z) (f : List (Record X) → Z → Int × Int), 0<seeds.length ∧
      succeeds (report xs) n seeds f (gain xs b) ∧ succeeds (report ys) n seeds f (gain ys b)) ↔
    intersects (gain xs b) (gain ys b) ∨
      3*((overlap (report xs) (report ys)).length:Int)^n≤2*(xs.length:Int)^n := by
  simpa only [reportLength] using thirds (n:=n) (reportLaw xs ys) (by simp [e,reportLength])
    (nonneg xs b) (nonneg ys b)

theorem fixedCounted (e : xs.length=ys.length) (b n : Nat) :
    (∃ (Z : Type) (seeds : List Z) (f : List (X × Nat) → Z → Int × Int), 0<seeds.length ∧
      succeeds (counted xs) n seeds f (gain xs b) ∧ succeeds (counted ys) n seeds f (gain ys b)) ↔
    intersects (gain xs b) (gain ys b) ∨
      3*((overlap (counted xs) (counted ys)).length:Int)^n≤2*(xs.length:Int)^n := by
  simpa only [counted,List.length_map] using thirds (n:=n) (countedLaw xs ys) (by simp [counted,e])
    (nonneg xs b) (nonneg ys b)

#print axioms fixedIndexed
#print axioms fixedCounted
end Sharp

end Stop
end Marginal
end Occupancy
