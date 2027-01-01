import DoubleBest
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

namespace Double
variable {z : X} {xs : List X}

open Hall.Seed
variable [DecidableEq C]

def cells (is : List I) (obs : I → List X) :=
  collect (is.flatMap obs)

theorem existsCell : x∈cells is obs ↔ used is obs x := by
  rw [cells,collectEq,member]
  rfl

theorem distinct (is : List I) (obs : I → List X) : (cells is obs).Nodup := by
  rw [cells,collectEq]
  exact nodup _

def group (is : List I) (obs : I → List X) (code : X → C) (v : C × List Nat) :=
  block (signature is obs code) (cells is obs) v

theorem inside {v : C × List Nat} :
    x∈group is obs code v ↔ used is obs x ∧ signature is obs code x=v := by
  simp only [group,block,List.mem_filter,existsCell,decide_eq_true_eq]

def paired (is : List I) (obs : I → List X) (code : X → C) (x : X) :=
  let v := signature is obs code x
  (v,(group is obs code v).idxOf x/2)

omit [DecidableEq C] in
theorem rankInj (p : x∈xs) (q : y∈xs) (e : xs.idxOf x=xs.idxOf y) : x=y := by
  have a := List.idxOf_lt_length_iff.mpr p
  have b := List.idxOf_lt_length_iff.mpr q
  have h := congrArg (fun i => xs[i]?) e
  simpa only [List.getElem?_eq_getElem a,List.getElem?_eq_getElem b,
    List.getElem_idxOf,Option.some.injEq] using h

theorem allowedPair (is : List I) (obs : I → List X) (code : X → C) :
    allowed is obs code 2 (paired is obs code) := by
  apply doubleLaw.mpr
  refine ⟨fun _ _ _ _ e => congrArg Prod.fst e,?_⟩
  intro x a y b e g z c h
  simp only [paired,Prod.mk.injEq] at g h
  let us := group is obs code (signature is obs code x)
  have u : x∈us := inside.mpr ⟨a,rfl⟩
  have v : y∈us := inside.mpr ⟨b,g.1.symm⟩
  have w : z∈us := inside.mpr ⟨c,h.1⟩
  have d := g.2
  have f := h.2
  rw [← g.1] at d
  rw [h.1] at f
  have k : us.idxOf x≠us.idxOf y := fun t => e (rankInj u v t)
  change us.idxOf x/2=us.idxOf y/2 at d
  change us.idxOf z/2=us.idxOf x/2 at f
  exact Or.imp (rankInj w u) (rankInj w v) (by omega)

#print axioms allowedPair
end Double
end Combined
end Posterior
end Occupancy
