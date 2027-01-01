import SeedIndexed
import SeedCheck
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

open Stop.Sharp Stop.Many
variable {target : I → Int} {b : Nat}

namespace Powers
variable {us : List X} {js : List I}

theorem drawn {l : List X} : l∈draws us n ↔ l.length=n ∧ l⊆us := by
  constructor
  · exact fun h => ⟨Mean.sizeOfDraw h,occurs h⟩
  rintro ⟨rfl,h⟩
  induction l with
  | nil => simp [draws]
  | cons x l ih =>
    obtain ⟨m,q⟩ := List.cons_subset.mp h
    exact List.mem_flatMap.mpr ⟨x,m,List.mem_map.mpr ⟨_,ih q,rfl⟩⟩

theorem subsetAdd {l r : List X} (d : l.Nodup) (p : r.Nodup) (h : l⊆r) (f : X → Int) :
    add l f=add r (fun x => if x∈l then f x else 0) := by
  let q := fun x => decide (x∈l)
  have e : l.Perm (r.filter q) := by
    apply (List.perm_ext_iff_of_nodup d (List.Pairwise.filter q p)).mpr
    intro x
    simp only [q,List.mem_filter,decide_eq_true_eq]
    exact ⟨fun m => ⟨h m,m⟩,And.right⟩
  rw [permAdd e]
  clear h e p
  induction r with
  | nil => rfl
  | cons x r ih => by_cases m : x∈l <;> simp [q,m,add] at ih ⊢ <;> rw [ih]

variable [DecidableEq X]

def cap (us xs : List X) := us.filter (fun x => decide (x∈xs))

theorem capLaw {l : List X} (p : l∈draws us n) :
    l∈draws (cap us xs) n ↔ l∈draws xs n := by
  rw [drawn,drawn]
  obtain ⟨e,h⟩ := drawn.mp p
  simp only [e,true_and]
  exact ⟨fun u _ m => of_decide_eq_true (List.mem_filter.mp (u m)).2,
    fun u x m => List.mem_filter.mpr ⟨h m,decide_eq_true (u m)⟩⟩

#print axioms capLaw
end Powers
end Seed
end Hall
end Occupancy
