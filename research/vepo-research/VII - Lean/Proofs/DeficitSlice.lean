import DeficitBands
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

theorem sectionCovered (x : X) (xs : List X) (ms : List (Feature S)) :
    covers ms (imageCols (fun s => (x,s)) (stripes xs ms)) := by
  intro f p
  obtain ⟨_,m,rfl⟩ := List.mem_map.mp p
  obtain ⟨y,_,b⟩ := List.mem_flatMap.mp m
  obtain ⟨a,l,rfl⟩ := List.mem_map.mp b
  by_cases e : x=y
  · subst y
    rw [show along (fun s => (x,s)) (row x a)=a by funext s;exact rowValue x a s]
    exact .feature l
  rw [show along (fun s => (x,s)) (row y a)=(fun _ => 0) by funext s;exact away y x a s e]
  exact .zero

theorem localSpan {g : Feature (X × S)} (p : Span (stripes xs ms) g) (x : X) :
    Span ms (fun s => g (x,s)) :=
  pass (sectionCovered x xs ms) (alongSpan _ p)

theorem atBand (x : X) (p : Span ms a) : Span (band x ms) (row x a) := by
  induction p with
  | zero =>
    rw [show row x (fun _ : S => 0)=(fun _ => 0) by funext z;simp [row,tensor,Rat.zero_mul]]
    exact .zero
  | feature m => exact .feature (List.mem_map_of_mem m)
  | @add a b _ _ l t =>
    rw [show row x (fun s => a s+b s)=(fun z => row x a z+row x b z)
      by funext z;simp [row,tensor,Rat.add_mul]]
    exact .add l t
  | @scale c a _ ih =>
    rw [show row x (fun s => c*a s)=(fun z => c*row x a z)
      by funext z;simp [row,tensor,Rat.mul_assoc]]
    exact .scale c ih

#print axioms localSpan
#print axioms atBand
end Deficit
end Schedule
end Shared
