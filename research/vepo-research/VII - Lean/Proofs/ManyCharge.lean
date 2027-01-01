import CapMarginal
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Many
open Sharp
variable {I : Type} {is : List I} {tail : I → List X} {accept : I → Y → Prop}
variable {f g c : Int} {estimate : List X → Z → Y}

def spaced (is : List I) (accept : I → Y → Prop) (c : Int) :=
  ∀ y, c≤add is (fun i => error (accept i) y)

theorem charge (h : spaced is accept c) (xs : List X) (tail : I → List X)
    (n : Nat) (seeds : List Z) (estimate : List X → Z → Y) :
    (seeds.length:Int)*((xs.length:Int)^n*c)≤
      add is (fun i => failures (xs++tail i) n seeds estimate (accept i)) := by
  simp only [failures]
  rw [exchange,← constant]
  apply weaker
  intro z _
  rw [← Mean.count,← constant]
  apply Int.le_trans (b:=add is (fun i =>
    add (draws xs n) (fun l => error (accept i) (estimate l z))))
  · rw [exchange]
    exact weaker (fun _ _ => h _)
  apply weaker
  intro i _
  exact eventSum _ _ _ (fun _ => by unfold error;split <;> decide)

#print axioms charge
end Many

end Stop
end Marginal
end Occupancy
