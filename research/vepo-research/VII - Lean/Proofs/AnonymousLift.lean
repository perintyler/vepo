import AnonymousUniform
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

variable [DecidableEq X]

theorem preserve (p : consistent mult (obs i)) (e : ∀ x∈obs i, mult x ∣ D)
    (base : Y) (u : X × Nat → Nat → Y) (g : Nat) (accept : I → Y → Prop) :
    wins obs accept (List.range (D*g)) (simulate mult D g base u) i=
      D*wins (fun j => labeled mult (obs j)) accept (List.range g) u i := by
  rw [wins,grouped p,wins,labeled,labelSum,← Mean.multiply]
  apply addExt
  intro x m
  rw [collectEq,member] at m
  exact uniform (e x m) base u (fun y => bit (accept i y)) g

theorem lift (p : ∀ i∈is, consistent mult (obs i))
    (e : ∀ i∈is, ∀ x∈obs i, mult x ∣ D) (base : Y) {u : X × Nat → Nat → Y}
    (h : achieves is (fun j => labeled mult (obs j)) accept a g (List.range g) u) :
    achieves is obs accept a g (List.range (D*g)) (simulate mult D g base u) := by
  intro i m
  rw [preserve (p i m) (e i m),List.length_range,Int.natCast_mul]
  have w := h i m
  rw [List.length_range,amount,size (p i m)] at w
  have := Int.mul_le_mul_of_nonneg_left w (Int.natCast_nonneg D)
  unfold amount
  grind

#print axioms preserve
#print axioms lift
end Anonymous
end Seed
end Hall
end Occupancy
