import SeedDistinct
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

theorem balance (obs : I → List X) (accept : I → Y → Prop) (seeds : List Z)
    (u : List X → Z → Y) (n : Nat) (i : I) :
    wins (fun j => draws (obs j) n) accept seeds u i=
      (seeds.length:Int)*((obs i).length:Int)^n-failures (obs i) n seeds u (accept i) := by
  have e (y : Y) : bit (accept i y)=1-error (accept i) y := by
    unfold bit error
    split <;> decide
  rw [wins,exchange]
  simp only [failures,e,addSub,constant,Mean.count,Int.mul_one]

theorem third (is : List I) (obs : I → List X) (t : I → Int)
    (n : Nat) (seeds : List Z) (u : List X → Z → Int × Int) :
    achieves is (fun j => draws (obs j) n) (fun i => quarter (t i)) 2 3 seeds u ↔
      ∀ i∈is, succeeds (obs i) n seeds u (t i) := by
  simp only [achieves,succeeds,amount,balance,Mean.count]
  exact forall_congr' (fun i => forall_congr' (fun _ => by
    rw [show ((2:Nat):Int)=2 by rfl,show ((3:Nat):Int)=3 by rfl]
    constructor <;> intro h <;> grind))

theorem existsLaw [DecidableEq X] (is : List I) (pop : I → List X) (b n : Nat) :
    Tables.indexed is pop b n=true ↔
      possible is (fun i => draws (report (pop i)) n) (fun i => quarter (gain (pop i) b)) 2 3 := by
  rw [Tables.indexedLaw]
  simp only [possible,third]

#print axioms existsLaw
end Seed
end Hall
end Occupancy
