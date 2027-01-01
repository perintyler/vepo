import PosteriorRisk
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable [DecidableEq X] {i j : I} {x y : X}

def proportional (is : List I) (obs : I → List X) (key : X → K) :=
  ∀ i∈is, ∀ j∈is, ∀ x y, key x=key y →
    (obs i).count x*(obs j).count y=(obs i).count y*(obs j).count x

theorem over {xs us : List X} (d : us.Nodup) (p : xs⊆us) (F : X → Int) :
    add xs F=add us (fun x => xs.count x*F x) := by
  rw [grouped (mult:=fun z => xs.count z) (fun _ _ => rfl),collectEq]
  rw [Powers.subsetAdd (nodup _) d (fun _ m => p ((member _ _).mp m))]
  apply addExt
  intro x _
  by_cases h : x∈xs
  · simp [member,h]
  simp [member,h,List.count_eq_zero_of_not_mem h]

theorem atPoint (xs : List X) (x : X) (F : X → Int) :
    add xs (fun z => F z*bit (z=x))=xs.count x*F x := by
  rw [← sumAt,Int.mul_comm,← Mean.multiply]
  apply addExt
  intro z _
  by_cases h : z=x <;> simp [bit,h]

#print axioms over
end Posterior
end Occupancy
