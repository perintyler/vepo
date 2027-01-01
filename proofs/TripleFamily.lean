import TripleTag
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

namespace Triple
open Transition

open Case

def works [DecidableEq X] (w : Case → List X) (is : List Case) (n : Nat) :=
  ∃ (Z : Type) (seeds : List Z) (est : List (Record X) → Z → Int × Int), 0<seeds.length ∧
  ∀ i∈is, succeeds (report (w i)) n seeds est (gain (w i) 240)

theorem sharpSubsets (is : List Case) (p : 0<is.length) (d : is.Nodup) (n : Nat) :
    works words is n ↔ 3*((is.length:Int)-1)*40^n≤is.length*(60:Int)^n := by
  have h := Many.exact (n:=n) (f:=1) (g:=3) (T:=60) (obs:=fun i => report (words i))
    p (by decide) (fun i _ => mass i) (fun i _ => by rw [split])
    ⟨d,fun i _ j _ => disjoint i j⟩ (fun i _ => accepted i) (known is)
  have t : (report common).length=40 := by rw [reportLength];rfl
  unfold works
  simp only [score]
  change (∃ (Z : Type) (seeds : List Z) (est : List (Record Nat) → Z → Int × Int),
    0<seeds.length ∧ ∀ i∈is, succeeds (report (words i)) n seeds est (target i)) ↔ _
  rw [← twoThirds]
  rw [t,Int.mul_one] at h
  exact h

#print axioms sharpSubsets
end Triple
end Many

end Stop
end Marginal
end Occupancy
