import RestoreBlock
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

theorem build (p : proportional is obs key) (h : divides is obs key D) :
    reconstruct is obs key D := by
  let active := fun k => ∃ j∈is, 0<(block key (obs j) k).length
  let row := fun k => if e : active k then normalize (block key (obs e.choose) k) D else []
  have keep : onKey is obs key D row := by
    intro i m x t
    have q : active (key x) := ⟨i,m,List.length_pos_of_mem
      (List.mem_filter.mpr ⟨t,by simp⟩)⟩
    simp only [row,dite_eq_left q]
    refine ⟨normalizeSize q.choose_spec.2 (rowBlock h q.choose_spec.1 _),?_⟩
    intro z a
    exact of_decide_eq_true (List.mem_filter.mp (normalizeSub _ _ a)).2
  refine ⟨row,keep,?_⟩
  intro i m
  apply List.perm_iff_count.mpr
  intro x
  rw [countRow (fun y r => (keep i m y r).2),copiesCount]
  by_cases e : active (key x)
  · simp only [row,dite_eq_left e,normalizeCount]
    have a := rowBlock h e.choose_spec.1 (key x) x
    apply Nat.eq_of_mul_eq_mul_left e.choose_spec.2
    rw [Nat.mul_left_comm,Nat.mul_div_cancel' a,blockCount key _ rfl]
    have w := blockCross p m e.choose_spec.1 x
    rw [Nat.mul_left_comm,Nat.mul_left_comm (block key (obs e.choose) _).length D,
      Nat.mul_comm _ ((obs e.choose).count x),Nat.mul_comm _ ((obs i).count x),w]
  have u : x∉obs i := fun t => e ⟨i,m,List.length_pos_of_mem
    (List.mem_filter.mpr ⟨t,by simp⟩)⟩
  simp [row,e,List.count_eq_zero_of_not_mem u]

#print axioms build
end Restore
end Posterior
end Occupancy
