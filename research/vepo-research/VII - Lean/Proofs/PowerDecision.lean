import PowerCover
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

open Stop.Sharp Stop.Many
variable {target : I → Int} {b : Nat}

namespace Powers
variable {us : List X} {js : List I}

variable [DecidableEq X]

theorem fixed (d : is.Nodup) (p : ∀ i∈is, (obs i).Nodup)
    (base : Y) (ans : I → Y) (v : ∀ i∈is, accept i (ans i))
    (h : Seed.apart is accept) (q : 0<g) (n a : Nat) :
    fast is obs n a g=true ↔ possible is (words obs n) accept a g := by
  rw [testLaw d]
  exact (fixedSeed d (fun i m => drawUnique (p i m) n) base ans v h q).1.symm

theorem compare (pop : I → List X) (b n : Nat)
    (d : is.Nodup)
    (h : ∀ i∈is, ∀ j∈is, i≠j → ¬intersects (gain (pop i) b) (gain (pop j) b)) :
    fast is (fun i => report (pop i)) n 2 3=Tables.indexed is pop b n := by
  apply Bool.eq_iff_iff.mpr
  rw [testLaw d,(Seed.law pop b n d h).1]
  rfl

#print axioms compare
end Powers
end Seed
end Hall
end Occupancy
