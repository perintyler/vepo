import DeficitProbes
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

variable {xs : List X}

noncomputable def witness (xs : List X) (bits : List (S → Bool)) :=
  boards bits (probes xs)

theorem attains (d : xs.Nodup) (c : ∀ x, x∈xs) (l : bits≠[]) :
    covers ((witness xs bits).flatMap outputs) (envelope xs (bits.map test)) := by
  have n := (probesLaw xs).1
  have p (b) (q : b∈bits) :
      covers ((witness xs bits).flatMap outputs) (outputs (b,probes xs)) :=
    includeAll (fun _ m => List.mem_flatMap.mpr ⟨_,List.mem_map_of_mem q,m⟩)
  intro f m
  rcases List.mem_cons.mp m with rfl|e
  · obtain ⟨b,q⟩ := List.exists_mem_of_ne_nil _ l
    obtain ⟨_,t⟩ := List.exists_mem_of_ne_nil _ n
    exact (inverseFlags t (p b q)).1
  obtain ⟨x,u,v⟩ := List.mem_flatMap.mp e
  obtain ⟨_,j,rfl⟩ := List.mem_map.mp v
  obtain ⟨b,q,rfl⟩ := List.mem_map.mp j
  have k := (probesLaw xs).2.2
  cases xs with
  | nil => cases u
  | cons y ys =>
    rcases List.mem_cons.mp u with rfl|o
    · exact remaining d c k n (p b q)
    exact (inverseFlags (k x o) (p b q)).2.2

noncomputable def worst (r : X × S → Prop) (xs : List X) (bits : List (S → Bool)) :=
  value (fun _ => True) xs (bits.map test) - value r xs (bits.map test)

theorem worstLaw (d : xs.Nodup) (c : ∀ x, x∈xs) (m : groups.map Prod.fst=bits) :
    gap r (groups.flatMap outputs)≤worst r xs bits ∧
    (gap r (groups.flatMap outputs)=worst r xs bits ↔
      ∀ g, Span (envelope xs (bits.map test)) g → (∀ z, r z → g z=0) →
        Span (groups.flatMap outputs) g) := by
  have e := gapLaw r (dominates d c m)
  unfold gap at e
  rw [valueFull d c,valueLaw d c] at e
  exact ⟨e.1,eq_comm.trans e.2⟩

theorem realizeWorst (r : X × S → Prop) (d : xs.Nodup) (c : ∀ x, x∈xs) (l : bits≠[]) :
    (witness xs bits).map Prod.fst=bits ∧ valid (witness xs bits) ∧
    (∀ g∈witness xs bits, g.2.length=max 1 (xs.length-1)) ∧
    gap r ((witness xs bits).flatMap outputs)=worst r xs bits := by
  obtain ⟨m,p⟩ := boardLaw l (probesLaw xs).1
  refine ⟨m,p,?_,(worstLaw (r:=r) d c m).2.mpr (fun _ h _ => pass (attains d c l) h)⟩
  intro g t
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp t
  exact (probesLaw xs).2.1

#print axioms worstLaw
#print axioms realizeWorst
end Deficit
end Schedule
end Shared
