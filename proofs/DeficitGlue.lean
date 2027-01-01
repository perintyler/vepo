import DeficitSlice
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

variable {u' : Feature (legal r)}

def fitting (r : X × S → Prop) (ms : List (Feature S)) (g : Feature (legal r)) :=
  ∀ x, Span (imageCols (fun s : Subtype (sectionAt r x) => s.val) ms) (along (includeAt r x) g)

theorem glue (p : fitting r ms u') (d : xs.Nodup) :
    ∃ f, Span (stripes xs ms) f ∧ ∀ z : legal r,
      f z.val=if z.val.1∈xs then u' z else 0 := by
  induction xs with
  | nil => exact ⟨_,.zero,by simp⟩
  | cons x xs ih =>
    obtain ⟨n,q⟩ := List.nodup_cons.mp d
    obtain ⟨f,b,t⟩ := ih q
    obtain ⟨a,h,e⟩ := liftAlong (p x)
    have k : Span (stripes (x::xs) ms) (fun z => row x a z+f z) :=
      .add (pass (includeAll (fun _ m => List.mem_append_left (stripes xs ms) m)) (atBand x h))
        (pass (includeAll (fun _ m => List.mem_append_right (band x ms) m)) b)
    refine ⟨_,k,?_⟩
    rintro ⟨⟨y,s⟩,l⟩
    have w := t ⟨(y,s),l⟩
    by_cases g : y=x
    · subst y
      have c : a s=u' ⟨(x,s),l⟩ := congrFun e ⟨s,l⟩
      simp [rowValue,c,w,n,Rat.add_zero]
    simp [away x y a s g,w,g,Rat.zero_add]

theorem fits (d : xs.Nodup) (c : ∀ x, x∈xs) :
    Span (imageCols (fun z : legal r => z.val) (stripes xs ms)) u' ↔ fitting r ms u' := by
  constructor
  · intro p x
    obtain ⟨f,b,rfl⟩ := liftAlong p
    exact alongSpan (fun s : Subtype (sectionAt r x) => s.val) (localSpan b x)
  intro p
  obtain ⟨f,b,e⟩ := glue p d
  have m : along (fun z : legal r => z.val) f=u' := by funext z;simp [along,e z,c]
  rw [← m]
  exact alongSpan _ b

#print axioms fits
end Deficit
end Schedule
end Shared
