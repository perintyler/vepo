import TransitionLaw
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

open BinaryMenu
def recode (f : X → Y) (z : Record X) := (f z.1,z.2)

theorem recoded [DecidableEq X] [DecidableEq Y] {f : X → Y}
    (a : Embeds f) (xs : List X) :
    report (xs.map f)=(report xs).map (recode f) := by
  rw [report,report,← List.map_zipIdx,List.map_map,List.map_map]
  apply List.map_congr_left
  intro x _
  simp [recode,copies a]

theorem mapAdd (xs : List X) (f : X → Y) (g : Y → Int) :
    add (xs.map f) g=add xs (fun x => g (f x)) := by
  induction xs with
  | nil => rfl
  | cons x xs ih => rw [List.map_cons,add,add,ih]

theorem mapDraw (xs : List X) (n : Nat) (f : X → Y) (g : List Y → Int) :
    add (draws (xs.map f) n) g=add (draws xs n) (fun x => g (x.map f)) := by
  induction n generalizing g with
  | zero => rfl
  | succ n ih =>
    rw [factor,factor,mapAdd]
    apply addExt
    intro x _
    exact ih (fun l => g (f x::l))

def adapt (f : X → Y) (est : List (Record Y) → Z → Int × Int)
    (l : List (Record X)) := est (l.map (recode f))

theorem simulate [DecidableEq X] [DecidableEq Y] {f : X → Y}
    (a : Embeds f) {seeds : List Z} {est : List (Record Y) → Z → Int × Int}
    (h : succeeds (report (xs.map f)) n seeds est (gain (xs.map f) b)) :
    succeeds (report xs) n seeds (adapt f est) (gain xs b) := by
  rw [recoded a,Rare.mapGain a] at h
  unfold succeeds failures at *
  rw [List.length_map] at h
  simpa only [mapDraw,adapt] using h

#print axioms simulate
end Transition
end Marginal
end Occupancy
