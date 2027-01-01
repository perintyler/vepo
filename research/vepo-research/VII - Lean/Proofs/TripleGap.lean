import TriplePrices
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

def acceptCase (i : Case) := quarter (target i)
def output (i : Case) := (target i,(1:Int))

theorem accepted (i : Case) : acceptCase i (output i) := by
  have h := nonneg (words i) 240
  rw [score] at h
  unfold acceptCase output
  simp [quarter];omega

theorem gaps :
    5*target small<3*target middle ∧ 5*target middle<3*target large ∧
    5*target small<3*target large := by decide

theorem disjoint (a b : Case) (y : Int × Int) (p : acceptCase a y) (q : acceptCase b y) :
    a=b := by
  obtain ⟨u,v,w⟩ := gaps
  cases a <;> cases b <;> first | rfl | exact False.elim (separated u _ p q) |
    exact False.elim (separated v _ p q) | exact False.elim (separated w _ p q) |
    exact False.elim (separated u _ q p) | exact False.elim (separated v _ q p) |
    exact False.elim (separated w _ q p)

#print axioms gaps
#print axioms disjoint
end Triple
end Many

end Stop
end Marginal
end Occupancy
