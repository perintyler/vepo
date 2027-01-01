import DeficitValue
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

theorem piece (d : xs.Nodup) (a : Feature S) (f : Feature X) :
    ∃ g, Span (stripes xs [a]) g ∧
      ∀ z, g z=if z.1∈xs then tensor a f z else 0 := by
  let r' := fun _ : X × S => True
  let u := along (fun z : legal r' => z.val) (tensor a f)
  have p : fitting r' [a] u := by
    intro x
    have e : along (includeAt r' x) u=
        (fun s : Subtype (sectionAt r' x) => f x*along Subtype.val a s) := by
      funext s;exact Rat.mul_comm _ _
    rw [e]
    exact .scale _ (.feature List.mem_cons_self)
  obtain ⟨g,h,v⟩ := glue p d
  exact ⟨_,h,fun z => v ⟨z,trivial⟩⟩

theorem products (d : xs.Nodup) (c : ∀ x, x∈xs) (m : a∈ms) (f : Feature X) :
    Span (stripes xs ms) (tensor a f) := by
  obtain ⟨g,h,v⟩ := piece d a f
  have e : g=tensor a f := by funext z;simp [v,c]
  rw [← e]
  apply pass _ h
  apply includeAll
  intro u n
  obtain ⟨x,l,p⟩ := List.mem_flatMap.mp n
  obtain ⟨b,q,rfl⟩ := List.mem_map.mp p
  obtain rfl := List.mem_singleton.mp q
  exact List.mem_flatMap.mpr ⟨_,l,List.mem_map_of_mem m⟩

theorem dominates (d : xs.Nodup) (c : ∀ x, x∈xs) (m : groups.map Prod.fst=bits) :
    covers (envelope xs (bits.map test)) (groups.flatMap outputs) := by
  refine chain ?_ (emitFlags groups)
  intro g t
  obtain ⟨b,l,n⟩ := List.mem_flatMap.mp t
  obtain ⟨f,w,rfl⟩ := List.mem_map.mp n
  rcases List.mem_cons.mp l with rfl|v
  · obtain rfl := List.mem_singleton.mp w
    rw [show tensor (ones S) (ones X)=ones (X × S) by funext z;simp [tensor,ones]]
    exact .feature List.mem_cons_self
  obtain ⟨k,j,rfl⟩ := List.mem_map.mp v
  subst bits
  exact more (products d c (List.mem_map_of_mem (List.mem_map_of_mem j)) f) _

#print axioms dominates
end Deficit
end Schedule
end Shared
