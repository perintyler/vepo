import FiberSelectors
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

def maxAll (r : X × S → Prop) (bits : List (S → Bool)) :=
  ∀ gs : List (Group X S), gs.map Prod.fst=bits → valid gs →
    onRows r (gs.flatMap outputs)=amount gs

theorem maximalLaw [Nonempty X] (l : bits≠[]) :
    maxAll r bits ↔ free (ones S::bits.map test) ∧
      locally r (bits.map test) ∧ anchor r (bits.map test) := by
  have e (gs : List (Group X S)) (m : gs.map Prod.fst=bits) :
      rich gs ↔ free (ones S::bits.map test) := by
    rw [← m];simp [rich,Function.comp_def]
  constructor
  · intro p
    have k (gs : List (Group X S)) (m : gs.map Prod.fst=bits) (v : valid gs) :
        rank (gs.flatMap outputs)=amount gs := by
      have h : onRows r (gs.flatMap outputs)≤rank (gs.flatMap outputs) := neverMore _ _
      rw [p gs m v] at h
      exact Nat.le_antisymm (taggedLaw v).1 h
    have z : noLoss r bits := fun gs m v => (p gs m v).trans (k gs m v).symm
    obtain ⟨u,w⟩ := (correlated l).mp z
    obtain ⟨m,v⟩ := boardLaw l (show [fun _ : X => true]≠[] by simp)
    exact ⟨(e _ m).mp ((taggedLaw v).2.mp (k _ m v)),u,w ‹Nonempty X›⟩
  rintro ⟨h,u,w⟩ gs m v
  exact (sufficesTagged u w _ m v).trans ((taggedLaw v).2.mpr ((e _ m).mpr h))

#print axioms maximalLaw
end Schedule
end Shared
