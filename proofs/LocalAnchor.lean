import LocalFocus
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

def meet (r : X × S → Prop) (A B : X → List (Feature S)) :=
  good r A ∧ (Nonempty X → ∃ x, separates (sectionAt r x) (B x))

theorem focusLaw (c : ∀ x, covers (B x) (A x)) :
    good r (focus A B x) ↔ good r A ∧ separates (sectionAt r x) (B x) := by
  constructor
  · intro h
    have p : separates (sectionAt r x) (B x) := by simpa [focus] using h x
    refine ⟨?_,p⟩
    intro y
    by_cases w : y=x
    · subst y; exact fun _ v => p _ (pass (c x) v)
    simpa [focus,w] using h y
  rintro ⟨u,v⟩ y
  by_cases w : y=x
  · subst y;simpa [focus] using v
  simpa [focus,w] using u y

theorem anchorCost (c : ∀ x, covers (B x) (A x)) (d : xs.Nodup) (p : supported r A xs) :
    (∃ zs, allowed s zs ∧ zs.length≤k ∧ meet (addRows r zs) A B) ↔
      good (unionRows r s) A ∧ (Nonempty X →
        ∃ x, separates (sectionAt (unionRows r s) x) (B x) ∧
          cost r A xs+gap (sectionAt r x) (B x)≤k+gap (sectionAt r x) (A x)) := by
  constructor
  · rintro ⟨zs,a,n,u,v⟩
    refine ⟨(priceLaw d p).mp ⟨_,a,n,u⟩ |>.1,?_⟩
    intro e
    obtain ⟨x,l⟩ := v e
    obtain ⟨ys,j,t,m⟩ := extendSupport (B:=B) d p x
    obtain ⟨h,b⟩ := (priceLaw j t).mp ⟨_,a,n,(focusLaw c).mpr ⟨u,l⟩⟩
    exact ⟨x,((focusLaw c).mp h).2,by omega⟩
  rintro ⟨u,v⟩
  by_cases w : Nonempty X
  · obtain ⟨x,l,b⟩ := v w
    obtain ⟨ys,j,t,m⟩ := extendSupport (B:=B) d p x
    obtain ⟨zs,a,n,g⟩ := (priceLaw (s:=s) (k:=k) j t).mpr
      ⟨(focusLaw c).mpr ⟨u,l⟩,by omega⟩
    obtain ⟨h,y⟩ := (focusLaw c).mp g
    exact ⟨_,a,n,h,fun _ => ⟨x,y⟩⟩
  exact ⟨[],by simp [allowed],Nat.zero_le _,fun x => False.elim (w ⟨x⟩),
    fun e => False.elim (w e)⟩

#print axioms anchorCost
end Local
end Repair
end Schedule
end Shared
