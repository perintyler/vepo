import LocalAnchor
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

theorem fee (p : X → Prop) (fs : List (Feature X)) :
    gap p fs≤gap p (ones X::fs) ∧ gap p (ones X::fs)≤gap p fs+1 ∧
    (gap p (ones X::fs)=gap p fs ↔
      Span (imageCols (fun v : Subtype p => v.val) fs) (ones (Subtype p)) → Span fs (ones X)) := by
  let h := fun v : Subtype p => v.val
  obtain ⟨l,e⟩ := step h (ones X) fs
  refine ⟨l,?_,e⟩
  have b : rank (ones X::fs)≤rank fs+1 :=
    price.mp ⟨_,both (self [ones X]) (choiceLaw fs).2.1,Nat.le_refl _⟩
  have u : onRows p fs≤onRows p (ones X::fs) :=
    monotone (imageCover h (includeAll (fun _ n => List.mem_cons_of_mem _ n)))
  unfold gap
  omega

theorem eligibleAnchor (m : gap p (ones X::fs)=gap p fs) (w : ∀ x, p x → q x)
    (v : separates q fs) : separates q (ones X::fs) := by
  have u : covers (ones X::fs) fs := includeAll (fun _ n => List.mem_cons_of_mem _ n)
  intro g h z
  exact v _ ((gapLaw p u).2.mp m _ h (fun x n => z x (w x n))) z

noncomputable def toll (r : X × S → Prop) (ms : List (Feature S)) :=
  if Nonempty X ∧ ∀ x, gap (sectionAt r x) (ones S::ms)≠gap (sectionAt r x) ms then 1 else 0

theorem surcharge : toll r ms=1 ↔ Nonempty X ∧ ¬Span ms (ones S) ∧
    ∀ x, Span (imageCols (fun z : Subtype (sectionAt r x) => z.val) ms)
      (ones (Subtype (sectionAt r x))) := by
  unfold toll
  split
  · rename_i h
    obtain ⟨e,w⟩ := h
    obtain ⟨x⟩ := e
    refine ⟨fun _ => ⟨⟨x⟩,fun a => w x ((fee _ _).2.2.mpr (fun _ => a)),?_⟩,fun _ => rfl⟩
    intro y
    exact Classical.byContradiction (fun a => w y ((fee _ _).2.2.mpr (fun b => False.elim (a b))))
  rename_i h
  exact ⟨fun a => by contradiction,fun q => False.elim (h ⟨q.1,
    fun x a => q.2.1 ((fee _ _).2.2.mp a (q.2.2 x))⟩)⟩

#print axioms fee
#print axioms surcharge
end Local
end Repair
end Schedule
end Shared
