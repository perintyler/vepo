import JointBlocks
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

theorem refinementFails :
    allowed [()] triple same 3 (merge [0,1,2]) ∧
    refines [()] triple (merge [0,1]) (merge [0,1,2]) ∧
    ¬allowed [()] triple same 3 (merge [0,1]) := by
  refine ⟨⟨fun _ _ _ _ _ => rfl,(feasibleLaw (by decide)).mp (by decide)⟩,?_,?_⟩
  · exact (comparesLaw).mp (by decide)
  intro h
  exact (by decide : feasible [()] triple (merge [0,1]) 3≠true)
    ((feasibleLaw (by decide)).mpr h.2)

theorem pairsFail :
    [0,1,2]∈blocks [()] triple same 3 ∧
    ∀ s∈blocks [()] triple same 3, s.length≠2 := by
  constructor
  · decide
  have h : (blocks [()] triple same 3).all (fun s => decide (s.length≠2))=true := by decide
  simpa using h

#print axioms pairsFail
end Combined
end Posterior
end Occupancy
