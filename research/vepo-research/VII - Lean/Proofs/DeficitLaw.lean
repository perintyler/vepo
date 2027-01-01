import DeficitGrow
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Deficit

theorem equality (l : covers gs fs) :
    loss h gs=loss h fs ↔ hidden h gs fs := by
  constructor
  · intro e g m v
    have k : covers gs (g::fs) := by
      intro u p
      rcases List.mem_cons.mp p with rfl|n
      · exact m
      exact l _ n
    have t := Nat.le_antisymm (Nat.le_trans (grow h k) (Nat.le_of_eq e)) (step h g fs).1
    apply (step h g fs).2.mp t
    rw [show along h g=(fun _ => 0) by funext y;exact v y]
    exact .zero
  intro p
  have k : covers gs (gs++fs) := by
    intro u m
    rcases List.mem_append.mp m with n|n
    · exact .feature n
    exact l _ n
  rw [transportLoss h k (includeAll (fun _ n => List.mem_append_left _ n))]
  exact stay (fun _ m => p _ (pass k m))

noncomputable def gap (p : X → Prop) (fs : List (Feature X)) :=
  rank fs - onRows p fs

theorem gapLaw (p : X → Prop) (l : covers gs fs) :
    gap p fs≤gap p gs ∧ (gap p gs=gap p fs ↔
      ∀ g, Span gs g → (∀ x, p x → g x=0) → Span fs g) := by
  let i := fun z : Subtype p => z.val
  refine ⟨grow i l,(equality (h:=i) l).trans ?_⟩
  exact ⟨fun u g m v => u g m (fun z => v _ z.property),
         fun u g m v => u g m (fun x n => v ⟨x,n⟩)⟩

#print axioms equality
#print axioms gapLaw
end Deficit
end Schedule
end Shared
