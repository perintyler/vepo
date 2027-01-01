import TripleTransport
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

open BinaryMenu

def sites (i : Case) := menus 17 0 (words i)
def population (i : Case) := BinaryMenu.run (sites i) 138
def allCases := [small,middle,large]

theorem binary (i : Case) :
    (sites i).length=60 ∧ Long (sites i) 78 ∧ population i=(words i).map (code 60 17) := by
  have h : ∀ x∈words i, x≤17 := fun x m => Nat.le_of_lt_succ ((support i x).mp m)
  have p := aligned h 0
  have e := representation h
  rw [size] at p e
  exact ⟨p.1,p.2,e⟩

theorem publicStats (i j : Case) : menuSide 60 (population i) (population j) := by
  rw [(binary i).2.2,(binary j).2.2]
  exact mapped (inject 60 17) (control i j)

theorem family (is : List Case) (p : 0<is.length) (d : is.Nodup) (n : Nat) :
    works population is n ↔ 3*((is.length:Int)-1)*40^n≤is.length*(60:Int)^n := by
  have e : population=fun i => (words i).map (code 60 17) := funext (fun i => (binary i).2.2)
  rw [e,transport (inject 60 17),sharpSubsets is p d]

theorem separation :
    (∀ i j, i≠j → works population [i,j] 1) ∧
    ¬works population allCases 1 ∧ works population allCases 2 := by
  refine ⟨?_,?_,?_⟩
  · intro i j h
    rw [family _ (by simp) (by simp [h])]
    simp
  · rw [family _ (by decide) (by decide)]
    decide
  rw [family _ (by decide) (by decide)]
  decide

#print axioms publicStats
#print axioms family
#print axioms separation
end Triple
end Many

end Stop
end Marginal
end Occupancy
