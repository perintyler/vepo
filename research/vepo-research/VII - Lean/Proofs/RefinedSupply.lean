import AnonymousCounted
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

structure Refines (is : List I) (obs : I → List X) (fine : I → List Y)
    (erase : Y → X) : Prop where
  nodup : ∀ i∈is, (fine i).Nodup
  sum : ∀ i∈is, ∀ f : X → Int, add (fine i) (fun y => f (erase y))=add (obs i) f
  mem : ∀ i∈is, ∀ y∈fine i, ∀ j∈is, y∈fine j ↔ erase y∈obs j

noncomputable def fresh (obs : I → List X) (s : I → Prop) : List I → Int
  | [] => 0
  | i::js =>
    add (obs i) (fun x => bit (s i ∧ ¬ touches js (known obs) s x)) + fresh obs s js

theorem refinedSupply (p : Refines is obs fine erase)
    {us : List Y} (d : us.Nodup) (c : ∀ i∈is, fine i⊆us) (s : I → Prop) :
    supply is (known fine) s us=fresh obs s is := by
  induction is with
  | nil => simp [supply,touches,bit,constant,fresh]
  | cons i is ih =>
    have tail {j} (m : j∈is) := List.mem_cons_of_mem i m
    have a : Refines is obs fine erase :=
      ⟨fun j m => p.nodup j (tail m),fun j m => p.sum j (tail m),
        fun j m y r k t => p.mem j (tail m) y r k (tail t)⟩
    rw [fresh,← ih a (fun j m => c j (tail m)),← p.sum i List.mem_cons_self]
    have e : add (fine i) (fun y => bit (s i ∧ ¬ touches is (known obs) s (erase y)))=
        add (fine i) (fun y => bit (s i ∧ ¬ touches is (known fine) s y)) := by
      apply addExt
      intro y h
      have z := p.mem i List.mem_cons_self y h
      have w : touches is (known obs) s (erase y) ↔ touches is (known fine) s y := by
        constructor
        · rintro ⟨j,m,r,u⟩;exact ⟨j,m,r,(z j (tail m)).mpr u⟩
        rintro ⟨j,m,r,u⟩;exact ⟨j,m,r,(z j (tail m)).mp u⟩
      rw [w]
    rw [e,Powers.subsetAdd (p.nodup i List.mem_cons_self) d (c i List.mem_cons_self),
      supply,supply,← addBoth]
    apply addExt
    intro y _
    have u : touches (i::is) (known fine) s y ↔
        (s i ∧ y∈fine i) ∨ touches is (known fine) s y := by
      simp [touches,known]
    rw [u]
    unfold bit
    grind

#print axioms refinedSupply
end Anonymous
end Seed
end Hall
end Occupancy
