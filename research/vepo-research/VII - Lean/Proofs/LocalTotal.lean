import LocalToll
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

variable {ms : List (Feature S)}

theorem priceWithToll (d : xs.Nodup) (p : supported r (fun _ => ms) xs) :
    (∃ zs, allowed s zs ∧ zs.length≤k ∧
      meet (addRows r zs) (fun _ => ms) (fun _ => ones S::ms)) ↔
    meet (unionRows r s) (fun _ => ms) (fun _ => ones S::ms) ∧
      cost r (fun _ => ms) xs + toll r ms≤k := by
  have c : ∀ _ : X, covers (ones S::ms) ms :=
    fun _ => includeAll (fun _ n => List.mem_cons_of_mem _ n)
  rw [anchorCost (B:=fun _ => ones S::ms) c d p]
  unfold meet
  constructor
  · rintro ⟨v,h⟩
    refine ⟨⟨v,fun e => ?_⟩,?_⟩
    · obtain ⟨x,m,_⟩ := h e
      exact ⟨x,m⟩
    by_cases e : Nonempty X
    · obtain ⟨x,_,b⟩ := h e
      have l := (fee (sectionAt r x) ms).1
      unfold toll
      split
      · rename_i w
        have := w.2 x
        omega
      omega
    have t : xs=[] := by cases xs with
      | nil => rfl
      | cons x _ => exact False.elim (e ⟨x⟩)
    simp [t,toll,e,cost]
  rintro ⟨⟨v,h⟩,b⟩
  refine ⟨v,?_⟩
  intro e
  by_cases w : ∃ x, gap (sectionAt r x) (ones S::ms)=gap (sectionAt r x) ms
  · obtain ⟨x,m⟩ := w
    exact ⟨x,eligibleAnchor m (fun _ l => Or.inl l) (v x),by omega⟩
  obtain ⟨x,n⟩ := h e
  have z : toll r ms=1 := ite_eq_left ⟨e,fun y a => w ⟨y,a⟩⟩
  have u := (fee (sectionAt r x) ms).2.1
  exact ⟨x,n,by omega⟩

#print axioms priceWithToll
end Local
end Repair
end Schedule
end Shared
