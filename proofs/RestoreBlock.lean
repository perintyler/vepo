import RestoreNormalize
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

omit [DecidableEq X] in
theorem blockSum (key : X → K) (k : K) (xs : List X) :
    ((block key xs k).length:Int)=add xs (fun y => bit (key y=k)) := by
  unfold block
  induction xs with
  | nil => simp [add]
  | cons y xs ih =>
    by_cases h : key y=k <;> simp [h,add,bit,Int.add_comm] at ih ⊢ <;> rw [ih]

theorem blockCross (p : proportional is obs key) (m : i∈is) (r : j∈is) (x : X) :
    (obs i).count x*(block key (obs j) (key x)).length=
    (obs j).count x*(block key (obs i) (key x)).length := by
  apply Int.ofNat_inj.mp
  rw [Int.natCast_mul,Int.natCast_mul,blockSum,blockSum,
    over (Seed.unique _ _) (covers r obs),over (Seed.unique _ _) (covers m obs),
    ← Mean.multiply,← Mean.multiply]
  apply addExt
  intro y _
  by_cases h : key y=key x
  · simp only [bit,h,↓reduceIte,Int.mul_one,← Int.natCast_mul,p i m j r x y h.symm,
      Nat.mul_comm ((obs i).count y)]
  simp [bit,h]

theorem rowBlock (h : divides is obs key D) (m : i∈is) (k : K) :
    ∀ x, (block key (obs i) k).length ∣ D*(block key (obs i) k).count x := by
  intro x
  by_cases e : x∈block key (obs i) k
  · obtain ⟨t,r⟩ := List.mem_filter.mp e
    have := h i m x t
    rw [blockCount key _ (of_decide_eq_true r),← of_decide_eq_true r]
    exact this
  simp [List.count_eq_zero_of_not_mem e]

#print axioms blockCross
end Restore
end Posterior
end Occupancy
