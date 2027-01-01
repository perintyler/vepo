import RefinedDecision
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

namespace Anonymous
variable {D : Nat} {mult : X → Nat}

variable {fine : I → List Y} {erase : Y → X}

variable [DecidableEq X]

theorem sumAt (xs : List X) (x : X) : add xs (fun y => bit (y=x))=(xs.count x:Int) := by
  induction xs with
  | nil => simp [add]
  | cons y xs ih =>
    by_cases e : y=x <;> simp [add,ih,e,bit,Int.add_comm] at *

theorem agrees (p : Refines is obs fine erase) {j : I}
    (m : i∈is) (r : j∈is) (a : x∈obs i) (b : x∈obs j) :
    (obs i).count x=(obs j).count x := by
  apply Int.ofNat_inj.mp
  rw [← sumAt,← sumAt,← p.sum i m,← p.sum j r,
    restrict (p.nodup i m) m,restrict (p.nodup j r) r]
  apply addExt
  intro y _
  by_cases e : erase y=x
  · have w : y∈fine i ↔ y∈fine j := by
      exact ⟨fun u => (p.mem i m y u j r).mpr (e.symm ▸ b),
        fun u => (p.mem j r y u i m).mpr (e.symm ▸ a)⟩
    simp only [w]
  simp [bit,e]

theorem refinesIff (is : List I) (obs : I → List X) :
    (∃ (Y : Type) (fine : I → List Y) (erase : Y → X), Refines is obs fine erase) ↔
    ∃ mult, ∀ i∈is, consistent mult (obs i) := by
  constructor
  · rintro ⟨Y,fine,f,p⟩
    let seen := fun x => ∃ i∈is, x∈obs i
    refine ⟨fun x => if h : seen x then (obs h.choose).count x else 0,?_⟩
    intro i m x a
    have h : seen x := ⟨i,m,a⟩
    simp only [dite_eq_left h]
    exact agrees p h.choose_spec.1 m h.choose_spec.2 a
  rintro ⟨_,p⟩
  exact ⟨_,_,_,refineLabels p⟩

#print axioms refinesIff
end Anonymous
end Seed
end Hall
end Occupancy
