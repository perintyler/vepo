import RepairBound
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

variable {F : List (Feature X) → Prop}

def directed (F : List (Feature X) → Prop) :=
  ∀ fs, F fs → ∀ gs, F gs → ∃ us, F us ∧ covers us fs ∧ covers us gs

def maximumAt (F : List (Feature X) → Prop) (p : X → Prop) (fs : List (Feature X)) :=
  F fs ∧ ∀ gs, F gs → gap p gs≤gap p fs

def uniform (F : List (Feature X) → Prop) (p : X → Prop) :=
  ∀ fs, F fs → separates p fs

theorem peak (e : ∃ fs, F fs) (w : ∀ fs, F fs → gap p fs≤k) :
    ∃ fs, maximumAt F p fs := by
  induction k with
  | zero =>
    obtain ⟨fs,m⟩ := e
    exact ⟨_,m,fun gs n => Nat.le_trans (w gs n) (Nat.zero_le _)⟩
  | succ k ih =>
    by_cases h : ∃ fs, F fs ∧ gap p fs=k+1
    · obtain ⟨fs,m,b⟩ := h
      exact ⟨_,m,fun gs n => by rw [b];exact w gs n⟩
    exact ih (fun gs n => by
      have l := w gs n
      have t : gap p gs≠k+1 := fun a => h ⟨_,n,a⟩
      omega)

theorem common (d : directed F) (m : maximumAt F p fs) (n : F gs)
    {g : Feature X} (h : Span gs g) (u : ∀ x, p x → g x=0) : Span fs g := by
  obtain ⟨vs,t,l,v⟩ := d _ m.1 _ n
  obtain ⟨b,e⟩ := gapLaw p l
  exact e.mp (Nat.le_antisymm (m.2 _ t) b) _ (pass v h) u

theorem transfer (d : directed F) (m : maximumAt F p fs) (i : ∀ x, p x → t x) :
    uniform F t ↔ separates t fs := by
  constructor
  · exact fun a => a _ m.1
  intro a gs n g v u
  exact a _ (common d m n v (fun x h => u _ (i x h))) u

#print axioms peak
#print axioms transfer
end Repair
end Schedule
end Shared
