import DeficitBand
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

theorem splitBands (n : x∉xs) :
    onRows r (stripes (x::xs) ms)=onRows (sectionAt r x) ms + onRows r (stripes xs ms) := by
  rw [← bandRank,show stripes (x::xs) ms=band x ms++stripes xs ms by simp [stripes]]
  unfold onRows
  rw [show imageCols (fun z : legal r => z.val) (band x ms++stripes xs ms)=
      imageCols Subtype.val (band x ms)++imageCols (fun z : legal r => z.val) (stripes xs ms)
      by simp [imageCols]]
  apply separate
  intro f p q
  funext z
  rcases z with ⟨⟨y,s⟩,m⟩
  apply Classical.byContradiction
  intro k
  obtain ⟨_,t,b⟩ := nonzero p k
  obtain ⟨_,l,rfl⟩ := List.mem_map.mp t
  obtain ⟨a,_,rfl⟩ := List.mem_map.mp l
  by_cases e : y=x
  · subst y
    obtain ⟨_,v,c⟩ := nonzero q k
    obtain ⟨_,j,rfl⟩ := List.mem_map.mp v
    obtain ⟨u,w,g⟩ := List.mem_flatMap.mp j
    obtain ⟨d,_,rfl⟩ := List.mem_map.mp g
    exact c (away u x d s (fun e => n (e.symm ▸ w)))
  exact b (away x y a s e)

noncomputable def subtotal (r : X × S → Prop) (xs : List X) (ms : List (Feature S)) :=
  (xs.map (fun x => onRows (sectionAt r x) ms)).sum

theorem sumBands (d : xs.Nodup) : onRows r (stripes xs ms)=subtotal r xs ms := by
  induction xs with
  | nil =>
    have h : rank ([] : List (Feature (legal r)))=0 := full.mpr trivial
    exact h
  | cons x xs ih =>
    obtain ⟨u,v⟩ := List.nodup_cons.mp d
    rw [splitBands u,ih v]
    simp [subtotal]

#print axioms sumBands
end Deficit
end Schedule
end Shared
