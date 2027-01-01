import AnonymousLabels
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

variable [DecidableEq X]

def consistent (mult : X → Nat) (xs : List X) := ∀ x∈xs, mult x=xs.count x

theorem erased (h : consistent mult xs) : ((labeled mult xs).map Prod.fst).Perm xs := by
  rw [labeled,collectEq]
  apply List.perm_iff_count.mpr
  intro x
  rw [labelCount x (nodup _)]
  simp only [member]
  by_cases e : x∈xs
  · rw [ite_eq_left e,h x e]
  rw [ite_eq_right e,List.count_eq_zero_of_not_mem e]

theorem size (h : consistent mult xs) : (labeled mult xs).length=xs.length := by
  simpa using (erased h).length_eq

theorem grouped (h : consistent mult xs) (f : X → Int) :
    add xs f=add (collect xs) (fun x => mult x*f x) := by
  rw [← Stop.Sharp.permAdd (erased h),Transition.mapAdd,labeled,labelSum]
  simp only [constant,List.length_range]

theorem hide (obs : I → List X) (p : ∀ i∈is, consistent mult (obs i))
    (h : achieves is obs accept a g seeds est) :
    achieves is (fun i => labeled mult (obs i)) accept a g seeds (fun y => est y.1) := by
  intro i m
  have u := h i m
  unfold wins amount at *
  rw [size (p i m)]
  rw [← Stop.Sharp.permAdd (erased (p i m)),Transition.mapAdd] at u
  exact u

#print axioms hide
end Anonymous
end Seed
end Hall
end Occupancy
