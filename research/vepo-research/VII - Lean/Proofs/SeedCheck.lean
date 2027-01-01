import SeedLaw
import HallTest
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

variable [DecidableEq X]

def collect : List X → List X
  | [] => []
  | x::xs =>
    let l := collect xs
    if x∈l then l else x::l

theorem collectEq (xs : List X) : collect xs=Cache.pack id xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [collect,Cache.pack,ih]
    dsimp only [id_eq]
    by_cases e : x∈Cache.pack id xs <;> simp [e]

def check (is : List I) (obs : I → List X) (a g : Nat) :=
  Hall.test is (fun i x => decide (x.1∈obs i)) (amount obs a)
    (tickets (collect (is.flatMap obs)) g)

theorem executable (d : is.Nodup) (obs : I → List X) (a g : Nat) :
    check is obs a g=true ↔ enough is obs a g := by
  rw [check,collectEq]
  have p := ticketUnique (unique is obs) g
  change test is (fun i x => decide (x.1∈obs i)) (amount obs a) (tickets (keys is obs) g)=true ↔ _
  rw [testLaw d p,hall d p,capacity]
  simp only [decide_eq_true_eq]
  rfl

#print axioms executable
end Seed
end Hall
end Occupancy
