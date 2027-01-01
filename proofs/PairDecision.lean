import PairOverlap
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


theorem freePlan (p : ok y) (q : 0≤r) (xs : List X) (d : Int) :
    eventual xs [()] (fun _ _ => some y) ok ∧
    within xs [()] (fun _ _ => some y) r d := by
  have e (n : Nat) := halt (P:=fun _ => some y) (l:=[]) (y:=y) xs n ok rfl
  have u (n : Nat) := Int.pow_nonneg (Int.natCast_nonneg xs.length) (m:=n)
  constructor
  · intro j m
    refine ⟨0,?_⟩
    intro n _
    simp [volume,wins,add,(e n).1,delivered,p]
    exact Int.mul_le_mul_of_nonneg_right (by omega) (u n)
  intro n
  simpa [within,volume,work,add,(e n).2] using Int.mul_nonneg q (u n)

variable [DecidableEq X]

theorem decision (h : balanced xs ys) (e : xs.length=ys.length) (l : 0<xs.length)
    (p : a y) (q : c z) (w : 0≤r) (m : 0<d) :
    feasible xs ys a c r d ↔ (∃ x, a x ∧ c x) ∨
      (xs.length:Int)*d≤3*(privatePart xs ys).length*r := by
  by_cases b : ∃ x, a x ∧ c x
  · obtain ⟨x,i,j⟩ := b
    exact iff_of_true ⟨_,[()],fun _ _ => some x,by decide,(freePlan i w xs d).1,
      (freePlan j w ys d).1,(freePlan i w xs d).2,(freePlan j w ys d).2⟩ (Or.inl ⟨x,i,j⟩)
  obtain ⟨f,g,s,u,v⟩ := decompose h y z
  have k := f.length_eq
  have n := g.length_eq
  rw [List.length_append] at k n
  rw [← permFeasible f g,sharp (by omega) (by rw [List.length_append];omega)
    s u v (fun i j l => b ⟨i,j,l⟩) p q m,f.length_eq,or_iff_right b]

#print axioms decision
end Sharp

end Stop
end Marginal
end Occupancy
