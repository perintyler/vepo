import RefinedSupply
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

def condition (is : List I) (obs : I → List X) (a g : Nat) :=
  ∀ s, mass is s (amount obs a)≤g*fresh obs s is

theorem refinedEnough (p : Refines is obs fine erase) (a g : Nat) :
    enough is fine a g ↔ condition is obs a g := by
  have e (s) : mass is s (amount fine a)=mass is s (amount obs a) := by
    apply addExt
    intro i m
    have z := p.sum i m (fun _ => 1)
    rw [constant,constant,Int.mul_one,Int.mul_one] at z
    simp only [amount,z]
  unfold enough condition
  simp only [e,refinedSupply p (Seed.unique _ _) (fun _ m => covers m fine)]

theorem pulled (p : Refines is obs fine erase) (n : Nat) :
    Refines is (Powers.words obs n) (Powers.words fine n) (List.map erase) := by
  refine ⟨fun i m => drawUnique (p.nodup _ m) _,?_,?_⟩
  · intro i m f
    unfold Powers.words
    induction n generalizing f with
    | zero => rfl
    | succ n ih =>
      rw [factor,factor,← p.sum i m]
      apply addExt
      intro y _
      exact ih (fun l => f (erase y::l))
  intro i m l r j t
  unfold Powers.words at *
  rw [Powers.drawn,Powers.drawn,List.length_map]
  have u := (Powers.drawn.mp r).2
  constructor
  · rintro ⟨q,h⟩
    refine ⟨q,?_⟩
    intro x k
    obtain ⟨y,z,rfl⟩ := List.mem_map.mp k
    exact (p.mem i m y (u z) j t).mp (h z)
  rintro ⟨q,h⟩
  exact ⟨q,fun y z => (p.mem i m y (u z) j t).mpr (h (List.mem_map.mpr ⟨y,z,rfl⟩))⟩

#print axioms refinedEnough
#print axioms pulled
end Anonymous
end Seed
end Hall
end Occupancy
