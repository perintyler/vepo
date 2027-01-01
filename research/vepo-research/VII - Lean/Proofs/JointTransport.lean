import JointTransfer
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

omit [DecidableEq X] in
theorem chain (p : refines is obs key code) (r : refines is obs code other) :
    refines is obs key other :=
  fun x a y b e => r x a y b (p x a y b e)

omit [DecidableEq X] in
theorem equalBlock [DecidableEq K] [DecidableEq Z]
    (p : refines is obs key other) (r : refines is obs other key)
    (m : i∈is) (a : x∈obs i) :
    block key (obs i) (key x)=block other (obs i) (other x) := by
  apply List.filter_congr
  intro y b
  have u : used is obs y := List.mem_flatMap.mpr ⟨i,m,b⟩
  have v : used is obs x := List.mem_flatMap.mpr ⟨i,m,a⟩
  exact Bool.eq_iff_iff.mpr (by simp only [decide_eq_true_eq];exact ⟨p y u x v,r y u x v⟩)

theorem transport (q : 0<D) (p : refines is obs key other) (r : refines is obs other key)
    (h : reconstruct is obs key D) : reconstruct is obs other D := by
  obtain ⟨a,b⟩ := (Restore.law q).mp h
  apply (Restore.law q).mpr
  constructor
  · rw [← factorLaw,← binaryLaw,← universalLaw,classify]
    exact chain r (classify.mp (universalLaw.mpr (binaryLaw.mpr (factorLaw.mpr a))))
  intro i m x t
  rw [← equalBlock p r m t]
  exact b i m x t

#print axioms transport
end Combined
end Posterior
end Occupancy
