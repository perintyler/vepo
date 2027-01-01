import PowerDecision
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

def labels (mult : X → Nat) (xs : List X) :=
  xs.flatMap (fun x => (List.range (mult x)).map (fun j => (x,j)))

theorem labelSum (mult : X → Nat) (xs : List X) (f : X × Nat → Int) :
    add (labels mult xs) f=
      add xs (fun x => add (List.range (mult x)) (fun j => f (x,j))) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [labels,List.flatMap_cons,appendSum,Transition.mapAdd,add]
    exact congrArg (_+·) ih

theorem labelUnique (mult : X → Nat) (p : xs.Nodup) : (labels mult xs).Nodup := by
  apply List.pairwise_flatMap.mpr
  constructor
  · intro x _
    apply List.pairwise_map.mpr
    exact (List.nodup_range (n:=mult x)).imp (fun h u => h (congrArg Prod.snd u))
  apply List.Pairwise.imp _ p
  intro x y h a m b k
  obtain ⟨z,_,rfl⟩ := List.mem_map.mp m
  obtain ⟨w,_,rfl⟩ := List.mem_map.mp k
  exact fun u => h (congrArg Prod.fst u)

variable [DecidableEq X]

def labeled (mult : X → Nat) (xs : List X) := labels mult (collect xs)

theorem unique (mult : X → Nat) (xs : List X) : (labeled mult xs).Nodup := by
  rw [labeled,collectEq]
  exact labelUnique _ (nodup _)

theorem labelCount (x : X) (p : xs.Nodup) (mult : X → Nat) :
    ((labels mult xs).map Prod.fst).count x=if x∈xs then mult x else 0 := by
  induction xs with
  | nil => simp [labels]
  | cons y xs ih =>
    obtain ⟨h,p⟩ := List.nodup_cons.mp p
    have v : ((List.range (mult y)).map (fun j => (y,j))).map Prod.fst=List.replicate (mult y) y := by
      apply List.ext_getElem (by simp)
      intro i m n
      simp
    rw [labels,List.flatMap_cons,List.map_append,v,List.count_append,List.count_replicate]
    unfold labels at ih
    rw [ih p]
    by_cases e : y=x
    · subst y;simp [h]
    simp [e,Ne.symm e]

#print axioms labelCount
end Anonymous
end Seed
end Hall
end Occupancy
