import LocalSlice
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

variable {F : List (Feature X) → Prop}

variable {bits : List (S → Bool)} {r s : X × S → Prop} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Local
variable {A B : X → List (Feature S)} {zs : List (X × S)}

def good (r : X × S → Prop) (A : X → List (Feature S)) :=
  ∀ x, separates (sectionAt r x) (A x)

def supported (r : X × S → Prop) (A : X → List (Feature S)) (xs : List X) :=
  ∀ x, x∉xs → separates (sectionAt r x) (A x)

noncomputable def cost (r : X × S → Prop) (A : X → List (Feature S)) (xs : List X) :=
  (xs.map (fun x => gap (sectionAt r x) (A x))).sum

theorem restrictMore (v : ∀ x, p x → q x) (h : separates p fs) :
    separates q fs := fun _ m u => h _ m (fun x l => u x (v x l))

theorem lowerCost (h : good (addRows r zs) A) (d : xs.Nodup) :
    cost r A xs ≤ zs.length := by
  apply Nat.le_trans _ (sumSlice d zs)
  have w (x : X) : gap (sectionAt r x) (A x)≤(slice zs x).length := by
    have j := h x
    rw [sliceAdded] at j
    exact ((bound (A x) (sectionAt r x) (fun _ => True) (slice zs x).length).mp
      ⟨_,fun _ _ => trivial,Nat.le_refl _,j⟩).2
  clear d
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    unfold cost at *
    rw [List.map_cons,List.sum_cons,List.map_cons,List.sum_cons]
    exact Nat.add_le_add (w x) ih

theorem thin (ys : List X) : ∃ xs : List X, xs.Nodup ∧ ∀ x∈ys, x∈xs := by
  induction ys with
  | nil => exact ⟨[],by simp⟩
  | cons y ys ih =>
    obtain ⟨xs,d,u⟩ := ih
    by_cases m : y∈xs
    · exact ⟨_,d,fun x n => (List.mem_cons.mp n).elim (fun e => e.symm ▸ m) (u x)⟩
    exact ⟨y::xs,List.nodup_cons.mpr ⟨m,d⟩,fun x n => List.mem_cons.mpr
      (Or.imp_right (u x) (List.mem_cons.mp n))⟩

theorem finiteBad (h : good (addRows r zs) A) :
    ∃ xs, xs.Nodup ∧ supported r A xs := by
  obtain ⟨xs,d,v⟩ := thin (zs.map Prod.fst)
  refine ⟨_,d,?_⟩
  intro x n
  apply restrictMore _ (h x)
  intro y m
  rcases m with w|l
  · exact w
  exact False.elim (n (v x (List.mem_map.mpr ⟨_,l,rfl⟩)))

#print axioms lowerCost
#print axioms finiteBad
end Local
end Repair
end Schedule
end Shared
