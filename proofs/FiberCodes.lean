import FiberFlags
import CutTransform
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

def pattern (bits : List (S → Bool)) (s : S) := bits.map (fun b => b s)

noncomputable def code (r : X × S → Prop) (bits : List (S → Bool)) (x : X) :=
  (Multilinear.Cut.cube bits.length).map fun w => decide (∃ s, r (x,s) ∧ pattern bits s=w)

def codes (bits : List (S → Bool)) :=
  Multilinear.Cut.cube (Multilinear.Cut.cube bits.length).length

theorem listedCode (x : X) (r : X × S → Prop) (bits : List (S → Bool)) :
    code r bits x∈codes bits := Multilinear.Cut.member.mpr (by simp [code])

theorem samePattern {s t : S} (e : pattern bits s=pattern bits t)
    (p : Span (bits.map test) a) : a s=a t := by
  apply agrees _ p
  intro u m
  obtain ⟨b,l,rfl⟩ := List.mem_map.mp m
  exact congrArg bit (List.map_inj_left.mp e _ l)

theorem transportOne {y : X} (e : code r bits x=code r bits y) (p : Span (bits.map test) a)
    (v : ∀ s, r (x,s) → a s=1) : ∀ s, r (y,s) → a s=1 := by
  intro s l
  have m : pattern bits s∈Multilinear.Cut.cube bits.length :=
    Multilinear.Cut.member.mpr (by simp [pattern])
  have q := List.map_inj_left.mp e _ m
  simp only [decide_eq_decide] at q
  obtain ⟨t,g,n⟩ := q.mpr ⟨s,l,rfl⟩
  exact (samePattern n p).symm.trans (v _ g)

#print axioms transportOne
end Schedule
end Shared
