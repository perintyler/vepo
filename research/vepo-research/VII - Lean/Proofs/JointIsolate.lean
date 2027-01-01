import JointChoose
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

open Restore
variable {D : Nat} {other : X → Z}

variable {s : List X}

def merge (s : List X) (x : X) := if x∈s then none else some x

theorem mergeEq : merge s x=merge s y ↔ x=y ∨ x∈s ∧ y∈s := by
  unfold merge
  split <;> split <;> simp_all <;> grind

theorem singleton (h : x∉s) (xs : List X) :
    (block (merge s) xs (merge s x)).length=xs.count x := by
  rw [List.count_eq_countP,List.countP_eq_length_filter]
  apply congrArg List.length
  apply List.filter_congr
  intro z _
  apply Bool.eq_iff_iff.mpr
  simp [mergeEq,h]

theorem isolate (q : 0<D) (h : allowed is obs code D key)
    (p : ∀ z, used is obs z → (z∈s ↔ key z=key x)) :
    allowed is obs code D (merge s) := by
  have t : refines is obs (merge s) key := by
    intro y a z b e
    rcases mergeEq.mp e with rfl | ⟨u,v⟩
    · rfl
    exact ((p y a).mp u).trans ((p z b).mp v).symm
  refine ⟨chain t h.1,(Restore.law q).mpr ?_⟩
  obtain ⟨a,b⟩ := (Restore.law q).mp h.2
  constructor
  · rw [← factorLaw,← binaryLaw,← universalLaw,classify]
    exact chain t (classify.mp (universalLaw.mpr (binaryLaw.mpr (factorLaw.mpr a))))
  intro i m y r
  by_cases e : y∈s
  · have u : key y=key x := (p y (List.mem_flatMap.mpr ⟨i,m,r⟩)).mp e
    have g : block (merge s) (obs i) (merge s y)=block key (obs i) (key y) := by
      apply List.filter_congr
      intro z v
      have w := p z (List.mem_flatMap.mpr ⟨i,m,v⟩)
      apply Bool.eq_iff_iff.mpr
      simp only [decide_eq_true_eq,mergeEq,w,u,e,and_true]
      exact ⟨fun h => h.elim (fun l => l ▸ u) id,Or.inr⟩
    rw [g]
    exact b i m y r
  rw [singleton e]
  exact Nat.dvd_mul_left _ _

#print axioms isolate
end Combined
end Posterior
end Occupancy
