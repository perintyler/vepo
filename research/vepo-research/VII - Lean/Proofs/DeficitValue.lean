import DeficitGlue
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

noncomputable def bonus (r : X × S → Prop) (ms : List (Feature S)) :=
  if ∀ x, Span (imageCols (fun s : Subtype (sectionAt r x) => s.val) ms)
      (ones (Subtype (sectionAt r x))) then 0 else 1

noncomputable def envelope (xs : List X) (ms : List (Feature S)) :=
  ones (X × S)::stripes xs ms

noncomputable def value (r : X × S → Prop) (xs : List X) (ms : List (Feature S)) :=
  subtotal r xs ms + bonus r ms

theorem valueLaw (d : xs.Nodup) (c : ∀ x, x∈xs) :
    onRows r (envelope xs ms)=value r xs ms := by
  unfold value
  rw [← sumBands d]
  change rank (ones (legal r)::imageCols (fun z : legal r => z.val) (stripes xs ms))=
    rank (imageCols (fun z : legal r => z.val) (stripes xs ms))+bonus r ms
  unfold bonus
  split
  · rename_i h
    exact unchanged.mpr ((fits d c).mpr h)
  rename_i h
  exact increase (fun p => h ((fits d c).mp p))

theorem allRows (fs : List (Feature X)) :
    onRows (fun _ => True) fs=rank fs :=
  (restrictLaw _ _).mpr (fun _ _ v x => v x trivial)

theorem valueFull (d : xs.Nodup) (c : ∀ x, x∈xs) :
    rank (envelope xs ms)=value (fun _ => True) xs ms := by
  rw [← valueLaw d c,allRows]

#print axioms valueLaw
#print axioms valueFull
end Deficit
end Schedule
end Shared
