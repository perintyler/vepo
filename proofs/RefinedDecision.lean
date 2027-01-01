import RefinedDraws
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

namespace Anonymous
variable {D : Nat} {mult : X → Nat}

variable {fine : I → List Y} {erase : Y → X}

variable [DecidableEq X]

theorem labelIn (mult : X → Nat) (xs : List X) (y : X × Nat) :
    y∈labeled mult xs ↔ y.1∈xs ∧ y.2<mult y.1 := by
  obtain ⟨x,j⟩ := y
  simp [labeled,labels,collectEq,member]

theorem refineLabels (p : ∀ i∈is, consistent mult (obs i)) :
    Refines is obs (fun i => labeled mult (obs i)) Prod.fst := by
  refine ⟨fun _ _ => unique _ _,?_,?_⟩
  · intro i m f
    rw [← Transition.mapAdd,Stop.Sharp.permAdd (erased (p _ m))]
  intro i _ y r j _
  rw [labelIn] at r ⊢
  simp [r.2]

def test (is : List I) (obs : I → List X) (mult : X → Nat) (n a g : Nat) :=
  Powers.fast is (fun i => labeled mult (obs i)) n a g

theorem same (p : ∀ i∈is, consistent mult (obs i)) (d : is.Nodup) (n a g : Nat) :
    test is obs mult n a g=true ↔
      enough is (fun i => labeled (weight mult) (draws (obs i) n)) a g := by
  rw [test,Powers.testLaw d,refinedEnough (pulled (refineLabels p) n)]
  exact (refinedEnough (refineLabels (obs:=Powers.words obs n)
    (fun i m => consistentDraws (p i m) n)) a g).symm

open Stop.Sharp Stop.Many

def decideCounted (is : List I) (pop : I → List X) (batches : Nat) :=
  test is (fun i => counted (pop i)) Prod.snd batches 2 3

theorem exactCounted (pop : I → List X) (b n : Nat)
    (d : is.Nodup)
    (h : ∀ i∈is, ∀ j∈is, i≠j → ¬intersects (gain (pop i) b) (gain (pop j) b)) :
    decideCounted is pop n=true ↔ can is pop b n := by
  rw [decideCounted,same (fun _ _ _ m => (countValue m).symm) d]
  exact (countedSeeds pop b n d h).1.symm

#print axioms exactCounted
end Anonymous
end Seed
end Hall
end Occupancy
