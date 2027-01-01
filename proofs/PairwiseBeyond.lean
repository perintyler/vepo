import PairwiseOptimize
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

def cubic : List Site :=
  [⟨0,[b],[a]⟩,⟨1,[b],[a]⟩,⟨2,[a],[b]⟩,⟨0,[a,a],[a,a]⟩]

def goal : Word := [a,a,b]
def gateNet : Net :=
  ⟨2,[⟨.fixed true,.aux 0,2⟩,⟨.aux 0,.var 0,2⟩,⟨.aux 0,.var 1,2⟩,⟨.aux 0,.var 2,2⟩]⟩

theorem cubicPrice (x : Bits) : energy goal cubic x =
    if x 0 && x 1 && x 2 then 2 else 4 := by
  rw [energy,dist,← fastLaw]
  simp only [cubic,renderStep,Site.word,show render [] x=[] by rfl]
  cases x 0 <;> cases x 1 <;> cases x 2 <;> rfl

theorem modeled : Models (energy goal cubic) gateNet := by
  intro x
  rw [cubicPrice]
  constructor
  · refine ⟨fun _ => x 0 && x 1 && x 2,?_⟩
    simp only [CutModel.value,gateNet,cost,side]
    cases x 0 <;> cases x 1 <;> cases x 2 <;> rfl
  intro h
  simp only [CutModel.value,gateNet,cost,side]
  cases x 0 <;> cases x 1 <;> cases x 2 <;> cases h 0 <;> decide

theorem beyond : Cuts (energy goal cubic) ∧ ¬ Pairwise (energy goal cubic) := by
  refine ⟨⟨gateNet,modeled⟩,?_⟩
  intro p
  have r := (representation (energySupport goal cubic)).mp p
  have e := r 0 (by decide) 1 (by decide) (fun _ => true)
  simp [mixed,cubicPrice,corner,base] at e

#print axioms beyond
end PairwiseCost
end Residual
end Alignment
end CutModel
