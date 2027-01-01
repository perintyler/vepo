import JointCuts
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

variable [DecidableEq C]

def cutTest (is : List I) (obs : I → List X) (code : X → C) (D : Nat) :=
  feasible is obs (cutKey is obs code D) D

omit [DecidableEq C] in
theorem commonLaw (q : 0<D) (p : top is obs code D key)
    (r : ∀ (Z : Type) (k : X → Z), top is obs code D k → refines is obs key k) :
    best is obs code D ↔ reconstruct is obs key D := by
  rw [topLaw q]
  exact ⟨transport q (below p) (r _ _ closure),transport q (r _ _ closure) (below p)⟩

theorem cutTestLaw (q : 0<D) :
    cutTest is obs code D=true ↔ best is obs code D := by
  rw [cutTest,feasibleLaw q]
  exact (commonLaw q (cutTop q) (fun _ _ p => cutRefines q p)).symm

theorem cutCorrect (q : 0<D) (h : cutTest is obs code D=true) :
    allowed is obs code D (cutKey is obs code D) ∧ top is obs code D (cutKey is obs code D) :=
  ⟨⟨cutRefines q (fun _ _ p => p.1),(feasibleLaw q).mp h⟩,cutTop q⟩

#print axioms cutTestLaw
#print axioms cutCorrect
end Combined
end Posterior
end Occupancy
