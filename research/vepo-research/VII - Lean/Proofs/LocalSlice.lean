import RepairPrice
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

variable {F : List (Feature X) → Prop}

variable {bits : List (S → Bool)} {r s : X × S → Prop} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Local
variable {A B : X → List (Feature S)} {zs : List (X × S)}

noncomputable def slice (zs : List (X × S)) (x : X) :=
  (zs.filter (fun z => decide (z.1=x))).map Prod.snd

theorem sliceLaw {y : S} : y∈slice zs x ↔ (x,y)∈zs := by
  constructor
  · intro m
    obtain ⟨⟨u,v⟩,h,e⟩ := List.mem_map.mp m
    simp only [List.mem_filter,decide_eq_true_eq] at h
    change v=y at e
    rw [← h.2,← e]
    exact h.1
  intro m
  exact List.mem_map.mpr ⟨(x,y),by simp [m],rfl⟩

theorem sliceAdded (r : X × S → Prop) (zs : List (X × S)) (x : X) :
    sectionAt (addRows r zs) x=addRows (sectionAt r x) (slice zs x) := by
  funext y;simp [sectionAt,addRows,sliceLaw]

theorem sumSlice (d : xs.Nodup) (zs : List (X × S)) :
    (xs.map (fun x => (slice zs x).length)).sum≤zs.length := by
  induction xs generalizing zs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨u,v⟩ := List.nodup_cons.mp d
    let p := fun z : X × S => decide (z.1=x)
    have a : xs.map (fun y => (slice zs y).length)=
        xs.map (fun y => (slice (zs.filter (fun z => !p z)) y).length) := by
      apply List.map_congr_left
      intro y m
      have n : y≠x := fun e => u (e ▸ m)
      simp only [slice,List.filter_filter]
      have e : (fun z : X × S => decide (z.1=y) && !p z)=(fun z => decide (z.1=y)) := by
        funext z
        by_cases w : z.1=y
        · simp [p,w,n]
        simp [w]
      rw [e]
    rw [List.map_cons,List.sum_cons,a]
    have b := ih v (zs.filter (fun z => !p z))
    have e : (zs.filter p).length+(zs.filter (fun z => !p z)).length=zs.length := by
      clear b a
      induction zs with
      | nil => rfl
      | cons z zs ind => cases w : p z <;> simp [w] <;> omega
    rw [show (slice zs x).length=(zs.filter p).length by simp [slice,p]]
    omega

#print axioms sumSlice
end Local
end Repair
end Schedule
end Shared
