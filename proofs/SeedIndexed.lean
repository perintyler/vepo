import SeedSuccess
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

theorem law [DecidableEq X] (pop : I → List X) (b n : Nat)
    (d : is.Nodup)
    (h : ∀ i∈is, ∀ j∈is, i≠j → ¬intersects (gain (pop i) b) (gain (pop j) b)) :
    (Tables.indexed is pop b n=true ↔
      enough is (fun i => draws (report (pop i)) n) 2 3) ∧
    (Tables.indexed is pop b n=true ↔
      ∃ est : List (Record X) → Nat → Int × Int, ∀ i∈is,
        succeeds (report (pop i)) n (List.range 3) est (gain (pop i) b)) := by
  let ok := fun i => quarter (gain (pop i) b)
  let ans := fun i => (gain (pop i) b,(1:Int))
  have v (i) (_ : i∈is) : ok i (ans i) := by
    have := nonneg (pop i) b
    simp [ok,ans,quarter];omega
  have e : Seed.apart is ok := by
    intro i m j k y p q
    apply Classical.byContradiction
    intro w
    exact h i m j k w ((compatible (nonneg _ _) (nonneg _ _)).mp ⟨y,p,q⟩)
  have z := fixedSeed (a:=2) (g:=3) (obs:=fun i => draws (report (pop i)) n)
    d (fun i _ => indexed _ _) (0,1) ans v e (by decide)
  rw [existsLaw]
  simpa only [ok,third] using z

#print axioms law
end Seed
end Hall
end Occupancy
