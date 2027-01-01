import HallLaw
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

def subsets : List I → List (List I)
  | [] => [[]]
  | i::is => subsets is ++ (subsets is).map (i::·)

theorem realized (is : List I) (s : I → Prop) :
    is.filter (fun i => decide (s i))∈subsets is := by
  induction is with
  | nil => simp [subsets]
  | cons i is ih =>
    rw [subsets,List.filter_cons,List.mem_append]
    split
    · exact Or.inr (List.mem_map_of_mem ih)
    exact Or.inl ih

theorem inclusion {js : List I} (h : js∈subsets is) : js.Sublist is := by
  induction is generalizing js with
  | nil => simp [subsets] at h;simp [h]
  | cons i is ih =>
    rcases List.mem_append.mp h with m|m
    · exact (ih m).cons _
    obtain ⟨_,p,rfl⟩ := List.mem_map.mp m
    exact (ih p).cons_cons _

theorem select (d : is.Nodup) {js : List I} (p : js∈subsets is) :
    is.filter (fun i => decide (i∈js))=js := by
  induction is generalizing js with
  | nil => simp [subsets] at p;simp [p]
  | cons i is ih =>
    obtain ⟨e,d⟩ := List.nodup_cons.mp d
    rcases List.mem_append.mp p with m|m
    · have u : i∉js := fun t => e ((inclusion m).subset t)
      simp [u,ih d m]
    obtain ⟨ks,q,rfl⟩ := List.mem_map.mp m
    have h : is.filter (fun j => decide (j∈i::ks))=is.filter (fun j => decide (j∈ks)) := by
      apply List.filter_congr
      intro j t
      simp [show j≠i by rintro rfl;contradiction]
    rw [List.filter_cons,h,ih d q]
    simp

#print axioms select
end Hall
end Occupancy
