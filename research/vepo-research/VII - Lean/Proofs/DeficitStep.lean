import FiberMaximum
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

noncomputable def loss (h : Y → X) (fs : List (Feature X)) :=
  rank fs - rank (imageCols h fs)

theorem unchanged : rank (f::fs)=rank fs ↔ Span fs f := by
  rw [nested (includeAll (fun _ n => List.mem_cons_of_mem f n))]
  constructor
  · exact fun g => g f List.mem_cons_self
  intro p u m
  rcases List.mem_cons.mp m with rfl|n
  · exact p
  exact .feature n

theorem increase (p : ¬ Span fs f) : rank (f::fs)=rank fs+1 := by
  have u : rank (f::fs)≤rank fs+1 :=
    price.mp ⟨_,both (self [f]) (choiceLaw fs).2.1,Nat.le_refl _⟩
  have l : rank fs≤rank (f::fs) := monotone (includeAll (fun _ n => List.mem_cons_of_mem _ n))
  have w := mt unchanged.mp p
  omega

theorem step (h : Y → X) (f : Feature X) (fs : List (Feature X)) :
    loss h fs≤loss h (f::fs) ∧
    (loss h (f::fs)=loss h fs ↔ (Span (imageCols h fs) (along h f) → Span fs f)) := by
  unfold loss
  rw [show imageCols h (f::fs)=along h f::imageCols h fs from rfl]
  by_cases a : Span fs f
  · rw [unchanged.mpr a,unchanged.mpr (alongSpan h a)]
    simp [a]
  rw [increase a]
  by_cases b : Span (imageCols h fs) (along h f)
  · rw [unchanged.mpr b]
    have := neverMore h fs
    rw [Nat.succ_sub this]
    simp [a,b]
  rw [increase b]
  simp [b]

#print axioms step
end Deficit
end Schedule
end Shared
