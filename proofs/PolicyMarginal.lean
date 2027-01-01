import PolicyCheck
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

namespace Tables
open Game
variable {choices : List Y} {obs : I → List X}

variable [DecidableEq X]

def indexed (is : List I) (pop : I → List X) (b n : Nat) :=
  check is (fun i => report (pop i)) (fun i => gain (pop i) b) n 1 3

theorem indexedLaw (is : List I) (pop : I → List X) (b n : Nat) :
    indexed is pop b n=true ↔
    ∃ (Z : Type) (seeds : List Z) (est : List (Record X) → Z → Int × Int), 0<seeds.length ∧
      ∀ i∈is, succeeds (report (pop i)) n seeds est (gain (pop i) b) := by
  rw [indexed,checkLaw _ _ _ _ _ (by decide),twoThirds]

def raw (is : List I) (pop : I → List X) (b n : Nat) :=
  check is pop (fun i => gain (pop i) b) n 1 3

theorem rawLaw (is : List I) (pop : I → List X) (b n : Nat) :
    raw is pop b n=true ↔
    ∃ (Z : Type) (seeds : List Z) (est : List X → Z → Int × Int), 0<seeds.length ∧
      ∀ i∈is, succeeds (pop i) n seeds est (gain (pop i) b) := by
  rw [raw,checkLaw _ _ _ _ _ (by decide),twoThirds]

#print axioms indexedLaw
#print axioms rawLaw
end Tables
end Many

end Stop
end Marginal
end Occupancy
