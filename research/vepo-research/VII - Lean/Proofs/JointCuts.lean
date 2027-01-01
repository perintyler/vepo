import JointPairs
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

variable [DecidableEq C] {s : List X}

def side (s : List X) (x : X) := decide (x∈s)

def cuts (is : List I) (obs : I → List X) (code : X → C) (D : Nat) :=
  let ss := blocks is obs code D
  (Hall.subsets (support is obs)).filter (fun a =>
    ss.all (fun s => s.all (fun x => s.all (fun y => decide (side a x=side a y)))))

def cutKey (is : List I) (obs : I → List X) (code : X → C) (D : Nat) (x : X) :=
  (cuts is obs code D).map (fun a => side a x)

theorem cutLaw (q : 0<D) :
    s∈cuts is obs code D ↔ s∈Hall.subsets (support is obs) ∧ top is obs code D (side s) := by
  simp only [cuts,List.mem_filter,List.all_eq_true,decide_eq_true_eq,topBlocks q,constantOn]

theorem cutTop (q : 0<D) : top is obs code D (cutKey is obs code D) := by
  intro Z k h x a y b e
  exact List.map_congr_left (fun _ r => ((cutLaw q).mp r).2 Z k h x a y b e)

theorem cutRefines (q : 0<D) (p : top is obs code D key) :
    refines is obs (cutKey is obs code D) key := by
  intro x a y b e
  let s := (support is obs).filter (fun z => decide (key z=key y))
  have f (z) (m : used is obs z) : side s z=true ↔ key z=key y := by
    simp [side,s,support,show z∈is.flatMap obs from m]
  have v : s∈cuts is obs code D := by
    apply (cutLaw q).mpr
    refine ⟨Hall.realized _ (fun z => key z=key y),?_⟩
    intro Z k h u r w t l
    apply Bool.eq_iff_iff.mpr
    rw [f u r,f w t,p Z k h u r w t l]
  apply (f x a).mp
  exact (List.map_inj_left.mp e s v).trans ((f y b).mpr rfl)

#print axioms cutRefines
end Combined
end Posterior
end Occupancy
