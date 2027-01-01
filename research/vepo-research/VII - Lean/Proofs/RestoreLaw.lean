import RestoreBuild
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

theorem law (q : 0<D) :
    reconstruct is obs key D ↔ proportional is obs key ∧ divides is obs key D := by
  refine ⟨?_,fun h => build h.1 h.2⟩
  rintro ⟨row,h,p⟩
  have a {i} (m : i∈is) := constraints h p m
  constructor
  · intro i m j r x y e
    apply Nat.eq_of_mul_eq_mul_left (Nat.mul_pos q q)
    calc
      _ = (D*(obs i).count x)*(D*(obs j).count y) := by ac_rfl
      _ = (D*(obs i).count y)*(D*(obs j).count x) := by
        rw [← a m,← a r,← a m,← a r,e]
        ac_rfl
      _ = _ := by ac_rfl
  intro i m x _
  exact ⟨_,(a m x).symm⟩

#print axioms law
end Restore
end Posterior
end Occupancy
