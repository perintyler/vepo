import ManyApart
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

theorem exact {tag : X → Option Y} {answer : I → Y} {obs : I → List X}
    (p : 0<is.length) (q : 0<g) (e : ∀ i∈is, (xs++tail i).length=T)
    (b : ∀ i∈is, (obs i).Perm (xs++tail i))
    (h : apart is accept) (a : ∀ i∈is, accept i (answer i))
    (v : reveals xs tail is accept tag) :
    fits is obs accept n f g ↔
      g*((is.length:Int)-1)*(xs.length:Int)^n≤is.length*f*(T:Int)^n :=
  (permFits b).trans (law p q e (spacedApart h) (guessEach is answer a p) v)

theorem twoThirds {obs : I → List X} {score : I → Int} :
    fits is obs (fun i => quarter (score i)) n 1 3 ↔
      ∃ (Z : Type) (seeds : List Z) (est : List X → Z → Int × Int), 0<seeds.length ∧
        ∀ i∈is, succeeds (obs i) n seeds est (score i) := by
  simp only [fits,succeeds,volume,Int.one_mul]

#print axioms exact
#print axioms twoThirds
end Many

end Stop
end Marginal
end Occupancy
