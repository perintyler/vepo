import DeficitEnvelope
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

theorem selected {ws : List (Feature (X × S))} {b : S → Bool}
    (l : ∀ y∈xs, atom y∈ts) (p : covers ws (outputs (b,ts))) :
    covers ws (stripes xs [test b]) := by
  intro g m
  obtain ⟨x,w,n⟩ := List.mem_flatMap.mp m
  obtain ⟨u,h,rfl⟩ := List.mem_map.mp n
  obtain rfl := List.mem_singleton.mp h
  exact (inverseFlags (l _ w) p).2.2

theorem remaining {ws : List (Feature (X × S))} {b : S → Bool}
    (d : (x::xs).Nodup) (c : ∀ y, y∈x::xs)
    (l : ∀ y∈xs, atom y∈ts) (n : ts≠[]) (p : covers ws (outputs (b,ts))) :
    Span ws (row x (test b)) := by
  obtain ⟨t,m⟩ := List.exists_mem_of_ne_nil _ n
  obtain ⟨u,v⟩ := List.nodup_cons.mp d
  obtain ⟨g,h,e⟩ := piece v (test b) (ones X)
  have j := subtract (inverseFlags m p).2.1 (pass (selected l p) h)
  have z : row x (test b)=(fun z => tensor (test b) (ones X) z-g z) := by
    funext ⟨y,s⟩
    by_cases w : y=x
    · subst y
      simp [e,u,rowValue,tensor,ones,Rat.mul_one,Rat.sub_eq_add_neg,Rat.neg_zero,Rat.add_zero]
    have a := (List.mem_cons.mp (c y)).resolve_left w
    simp [away _ _ _ _ w,e,a,Rat.sub_self]
  rw [z]; exact j

noncomputable def probes (xs : List X) :=
  if xs.tail=[] then [fun _ : X => true] else xs.tail.map atom

theorem probesLaw (xs : List X) :
    probes xs≠[] ∧ (probes xs).length=max 1 (xs.length-1) ∧
      ∀ y∈xs.tail, atom y∈probes xs := by
  unfold probes
  split
  · rename_i h
    have e := congrArg List.length h
    simp only [List.length_tail,List.length_nil] at e
    simp [e,h]
  rename_i h
  have e := List.length_pos_iff.mpr h
  simp only [List.length_tail] at e
  exact ⟨fun w => h (List.map_eq_nil_iff.mp w), by rw [List.length_map,List.length_tail,Nat.max_eq_right e],fun _ m => List.mem_map_of_mem m⟩

#print axioms remaining
#print axioms probesLaw
end Deficit
end Schedule
end Shared
