import StopMenu
import StopTransfer
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

open Transition Mean.Ratio BinaryMenu
variable {j m k' : Nat}

def policy (T b : Nat) : Estimator X Unit :=
  let n := 48*min T ((hi T b)/(lo T 4 b)).toNat
  fun _ => fixed n (fun l => Mean.estimate T b n l ())

theorem adaptiveUpper [DecidableEq X] (t : 64≤xs.length) (u : Bounded xs 4) (b : Nat) :
    success xs b [()] (policy xs.length b) ∧
    budget xs [()] (policy xs.length b) (48*level xs.length b) 1 := by
  have a := transfer (scaleUpper t u b)
  rw [Int.natCast_mul] at a
  exact a

#print axioms adaptiveUpper

end Stop
end Marginal
end Occupancy
