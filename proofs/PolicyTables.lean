import ManyExact
import GameLaw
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

def adequate (is : List I) (accept : I → Y → Prop) (choices : List Y) :=
  ∀ y, ∃ z∈choices, ∀ i∈is, accept i y → accept i z

def tables [DecidableEq X] (base : Y) (choices : List Y) : List X → List (X → Y)
  | [] => [fun _ => base]
  | x::xs => choices.flatMap fun y =>
    (tables base choices xs).map fun t z => if z=x then y else t z

theorem cover [DecidableEq X] (a : adequate is accept choices) (base : Y) (xs : List X)
    (u : X → Y) :
    ∃ t∈tables base choices xs, ∀ x∈xs, ∀ i∈is, accept i (u x) → accept i (t x) := by
  induction xs with
  | nil => exact ⟨_,List.mem_cons_self,by simp⟩
  | cons x xs ih =>
    obtain ⟨z,m,h⟩ := a (u x)
    obtain ⟨t,p,r⟩ := ih
    refine ⟨fun y => if y=x then z else t y,List.mem_flatMap.mpr
      ⟨z,m,List.mem_map.mpr ⟨t,p,rfl⟩⟩,?_⟩
    intro y l i d q
    dsimp only
    split
    · rename_i e;subst y;exact h i d q
    rename_i e
    exact r y ((List.mem_cons.mp l).resolve_left e) i d q

def domain (is : List I) (obs : I → List X) (n : Nat) :=
  is.flatMap (fun i => draws (obs i) n)

theorem observed {i : I} (m : i∈is) (h : l∈draws (obs i) n) : l∈domain is obs n :=
  List.mem_flatMap.mpr ⟨i,m,h⟩

#print axioms cover
end Tables
end Many

end Stop
end Marginal
end Occupancy
