import PairCounts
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

def intersects (u v : Int) := 3*u≤5*v ∧ 3*v≤5*u

theorem compatible {u v : Int} (l : 0≤u) (p : 0≤v) :
    (∃ x, quarter u x ∧ quarter v x) ↔ intersects u v := by
  constructor
  · rintro ⟨x,h,q⟩
    exact ⟨Int.le_of_mul_le_mul_right (Int.le_trans h.2.1 q.2.2) h.1,
      Int.le_of_mul_le_mul_right (Int.le_trans q.2.1 h.2.2) h.1⟩
  intro h
  unfold intersects at h
  exact ⟨(3*max u v,4),by simp only [quarter];omega⟩

theorem targetLaw [DecidableEq X] {u v : Int}
    (h : balanced xs ys) (e : xs.length=ys.length) (l : 0<xs.length)
    (a : 0≤u) (c : 0≤v) (w : 0≤r) (m : 0<d) :
    feasible xs ys (quarter u) (quarter v) r d ↔ intersects u v ∨
      (xs.length:Int)*d≤3*(privatePart xs ys).length*r := by
  rw [decision h e l (y:=(u,1)) (z:=(v,1)) (by simp [quarter];omega)
    (by simp [quarter];omega) w m,compatible a c]

variable [DecidableEq X]

theorem nonneg (xs : List X) (b : Nat) : 0≤gain xs b :=
  positive xs (fun x => Int.pow_nonneg (by have := List.count_le_length (a:=x) (l:=xs);omega))

theorem pairCost (e : xs.length=ys.length) (l : 0<xs.length)
    (b : Nat) (w : 0≤r) (m : 0<d) :
    feasible (report xs) (report ys) (quarter (gain xs b)) (quarter (gain ys b)) r d ↔
      intersects (gain xs b) (gain ys b) ∨
      (xs.length:Int)*d≤3*(privatePart (report xs) (report ys)).length*r := by
  simpa only [reportLength] using targetLaw (reportLaw xs ys) (by simp only [reportLength,e])
    (by rwa [reportLength]) (nonneg xs b) (nonneg ys b) w m

theorem anonymousCost (e : xs.length=ys.length) (l : 0<xs.length)
    (b : Nat) (w : 0≤r) (m : 0<d) :
    feasible (counted xs) (counted ys) (quarter (gain xs b)) (quarter (gain ys b)) r d ↔
      intersects (gain xs b) (gain ys b) ∨
      (xs.length:Int)*d≤3*(privatePart (counted xs) (counted ys)).length*r := by
  simpa only [counted,List.length_map] using targetLaw (countedLaw xs ys)
    (by simp [counted,e]) (by simpa [counted]) (nonneg xs b) (nonneg ys b) w m

#print axioms pairCost
#print axioms anonymousCost
end Sharp

end Stop
end Marginal
end Occupancy
