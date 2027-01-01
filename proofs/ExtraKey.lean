import RefineSharp
namespace Refinement
open Occupancy.Batch
variable {X K G : Type} {f : X → K} {g : X → G} {xs : List X} {bs : List (List X)}


theorem mapped (f : X → K) (xs : List X) : Cache.pack id (xs.map f)=Cache.pack f xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [List.map_cons,Cache.pack,Cache.pack.eq_2 f x xs]
    simp only [id_eq]
    split <;> split <;> grind

theorem natural (xs : List X) (f : X → K) (b : Nat) (u : List K → Int) :
    add (draws (xs.map f) b) u=add (draws xs b) (fun l => u (l.map f)) := by
  have v (l : List X) (r : K → Int) : add (l.map f) r=add l (fun x => r (f x)) := by
    induction l <;> simp_all [add]
  induction b generalizing u with
  | zero => rfl
  | succ b ih =>
    rw [factor,factor,v]
    apply addExt
    intro x _
    rw [ih]
    rfl

theorem total (xs : List X) (f : X → K) (b : Nat) :
    occupancy (xs.map f) b=cost (draws xs b) f := by
  unfold occupancy cost
  rw [natural]
  apply addExt
  intro s _
  rw [mapped]
  rfl

theorem unchanged (xs : List X) (f : X → K) (g : X → G) (b : Nat) :
    occupancy (xs.map (pair f g)) (b+2)=occupancy (xs.map f) (b+2) ↔ Safe f g xs := by
  rw [total,total]; exact iid b

theorem tight [DecidableEq X] {x y : X} (d : xs.Nodup) (l : x∈xs) (r : y∈xs) (e : x≠y)
    (b : Nat) :
    ∃ f : X → X, ¬Safe f id xs ∧
      occupancy (xs.map (pair f id)) (b+2)-occupancy (xs.map f) (b+2)=
      lowerBound xs.length (b+2) := by
  let f (i : X) := if i=x then y else i
  have s : Split f id x y := by simp [Split,f,e]
  refine ⟨f,fun t => e (t x l y r s.1),?_⟩
  rw [total,total,sharp d l r s]
  intro i _ j _ t
  simp only [Split,f,id_eq] at t
  split at t <;> split at t <;> grind
#print axioms unchanged
#print axioms tight
end Refinement
