import PairCost
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Sharp
variable {tag : X → Option Y} {y z : Y}

def left : List Nat := [0,0,0,0,0,1]
def right : List Nat := [0,0,1,1,1,1]

def simple (l : List Nat) (_ : Unit) : Int × Int :=
  if l.head?=some 0 then (15630,1) else (8448,1)

theorem wordOnly :
    privatePart left right=[] ∧ ¬balanced left right ∧
    ¬intersects (gain left 6) (gain right 6) ∧
    succeeds left 1 [()] simple (gain left 6) ∧
    succeeds right 1 [()] simple (gain right 6) := by
  have a : gain left 6=15630 := by decide
  have b : gain right 6=8448 := by decide
  rw [a,b]
  refine ⟨by decide,fun h => ?_,?_,?_,?_⟩
  · exact absurd (h 0 (by decide) (by decide)) (by decide)
  · unfold intersects;decide
  · simp [succeeds,failures,error,draws,add,left,simple,quarter]
  · simp [succeeds,failures,error,draws,add,right,simple,quarter]

#print axioms wordOnly
end Sharp

end Stop
end Marginal
end Occupancy
