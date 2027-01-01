import LocalCost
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

theorem patches (v : good (unionRows r s) A) (xs : List X) :
    ∃ zs, allowed s zs ∧ zs.length≤cost r A xs ∧
      ∀ x∈xs, separates (sectionAt (addRows r zs) x) (A x) := by
  induction xs with
  | nil => exact ⟨[],by simp [allowed,cost]⟩
  | cons x xs ih =>
    obtain ⟨zs,a,n,m⟩ := ih
    obtain ⟨ys,b,l,p⟩ := (bound (A x) (sectionAt r x) (sectionAt s x)
      (gap (sectionAt r x) (A x))).mpr ⟨v x,Nat.le_refl _⟩
    refine ⟨ys.map (Prod.mk x)++zs,?_,?_,?_⟩
    · intro z w
      rcases List.mem_append.mp w with h|t
      · obtain ⟨_,u,rfl⟩ := List.mem_map.mp h
        exact b _ u
      exact a _ t
    · unfold cost at *
      rw [List.map_cons,List.sum_cons,List.length_append,List.length_map]
      exact Nat.add_le_add l n
    intro y w
    rcases List.mem_cons.mp w with rfl|t
    · apply restrictMore _ p
      intro z u
      exact Or.imp_right (fun h => List.mem_append_left _ (List.mem_map_of_mem h)) u
    apply restrictMore _ (m y t)
    exact fun _ u => Or.imp_right (fun h => List.mem_append_right _ h) u

theorem upperCost (v : good (unionRows r s) A) (p : supported r A xs) :
    ∃ zs, allowed s zs ∧ zs.length≤cost r A xs ∧ good (addRows r zs) A := by
  obtain ⟨zs,a,n,t⟩ := patches v xs
  refine ⟨_,a,n,?_⟩
  intro x
  by_cases m : x∈xs
  · exact t _ m
  exact restrictMore (fun _ w => Or.inl w) (p _ m)

theorem priceLaw (d : xs.Nodup) (p : supported r A xs) :
    (∃ zs, allowed s zs ∧ zs.length≤k ∧ good (addRows r zs) A) ↔
      good (unionRows r s) A ∧ cost r A xs≤k := by
  constructor
  · rintro ⟨zs,a,n,b⟩
    exact ⟨fun x => restrictMore (fun _ w => Or.imp_right (a _) w) (b x),
      Nat.le_trans (lowerCost b d) n⟩
  rintro ⟨u,b⟩
  obtain ⟨zs,a,n,m⟩ := upperCost u p
  exact ⟨_,a,Nat.le_trans n b,m⟩

#print axioms upperCost
#print axioms priceLaw
end Local
end Repair
end Schedule
end Shared
