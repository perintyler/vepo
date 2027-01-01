import JointClosure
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

theorem residual (q : 0<D) : best is obs code D ↔
    cost is obs (closed is obs code D) ∣ D := by
  have t : top is obs code D (profile is obs) := by
    intro Z other h
    have p := (Restore.law q).mp h.2
    exact classify.mp (universalLaw.mpr (binaryLaw.mpr (factorLaw.mpr p.1)))
  have r := classify.mpr (below t)
  rw [universalLaw,binaryLaw,factorLaw] at r
  rw [topLaw q,costLaw q,and_iff_right r]

def triple (_ : Unit) := [0,1,2]
def same (_ : Nat) := ()
def left (x : Nat) := decide (x=2)
def right (x : Nat) := decide (x=0)

theorem noTop : ¬best [()] triple same 2 := by
  rintro ⟨K,key,h,f⟩
  have a : allowed [()] triple same 2 left :=
    ⟨fun _ _ _ _ _ => rfl,(feasibleLaw (by decide)).mp (by decide)⟩
  have b : allowed [()] triple same 2 right :=
    ⟨fun _ _ _ _ _ => rfl,(feasibleLaw (by decide)).mp (by decide)⟩
  have u : used [()] triple 0 := by unfold used;decide
  have v : used [()] triple 1 := by unfold used;decide
  have w : used [()] triple 2 := by unfold used;decide
  have p : key 0=key 1 := f _ _ a 0 u 1 v rfl
  have r : key 1=key 2 := f _ _ b 1 v 2 w rfl
  have g (x : Nat) (m : used [()] triple x) : key x=key 2 := by
    simp [used,triple] at m
    rcases m with rfl|rfl|rfl
    · exact p.trans r
    · exact r
    rfl
  have e : refines [()] triple same key := fun x m y t _ => (g x m).trans (g y t).symm
  have s := transport (by decide : 0<2) h.1 e h.2
  exact (by decide : feasible [()] triple same 2≠true) ((feasibleLaw (by decide)).mpr s)

#print axioms residual
#print axioms noTop
end Combined
end Posterior
end Occupancy
