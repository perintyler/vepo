import RepairUniform
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

variable {F : List (Feature X) → Prop}

variable {bits : List (S → Bool)} {r s : X × S → Prop} {ts : List (X → Bool)} {groups : List (Group X S)}

def family (X : Type) (bits : List (S → Bool)) (fs : List (Feature (X × S))) :=
  ∃ groups : List (Group X S), groups.map Prod.fst=bits ∧ valid groups ∧
    groups.flatMap outputs=fs

theorem familyLaw : uniform (family X bits) r ↔ noLoss r bits := by
  constructor
  · exact fun u _ m v => (restrictLaw _ _).mpr (u _ ⟨_,m,v,rfl⟩)
  rintro h _ ⟨_,m,v,rfl⟩
  exact (restrictLaw _ _).mp (h _ m v)

theorem pooled (m : groups.map Prod.fst=bits)
    (p : ∀ t∈groups.flatMap Prod.snd, t∈ts) :
    covers ((boards bits ts).flatMap outputs) (groups.flatMap outputs) := by
  subst bits
  apply includeAll
  intro f v
  obtain ⟨⟨a,us⟩,n,b⟩ := List.mem_flatMap.mp v
  obtain ⟨t,l,w⟩ := List.mem_flatMap.mp b
  have k : (a,ts)∈boards (groups.map Prod.fst) ts :=
    List.mem_map_of_mem (List.mem_map_of_mem n)
  exact List.mem_flatMap.mpr ⟨_,k,List.mem_flatMap.mpr
    ⟨_,p t (List.mem_flatMap.mpr ⟨_,n,l⟩),w⟩⟩

theorem directedGroups (X : Type) (bits : List (S → Bool)) : directed (family X bits) := by
  rintro _ ⟨g,m,v,rfl⟩ _ ⟨h,n,_,rfl⟩
  have a : bits≠[] := by rw [← m];simp [v.1]
  let ts := (fun _ : X => true)::(g.flatMap Prod.snd++h.flatMap Prod.snd)
  obtain ⟨w,b⟩ := boardLaw (ts:=ts) a (by simp [ts])
  exact ⟨_,⟨_,w,b,rfl⟩,pooled m (fun _ l => List.mem_cons_of_mem _ (List.mem_append_left _ l)),
    pooled n (fun _ l => List.mem_cons_of_mem _ (List.mem_append_right _ l))⟩

#print axioms familyLaw
#print axioms directedGroups
end Repair
end Schedule
end Shared
