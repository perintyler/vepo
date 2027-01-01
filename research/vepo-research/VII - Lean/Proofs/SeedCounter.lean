import SeedRepeat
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

def one := [0,0,0,1,1]
def two := [0,0,0,2,3]

def pair (xs ys : List X) (seeds : List Z) :=
  ∃ est : List X → Z → Int × Int,
    succeeds xs 1 seeds est (gain one 3) ∧ succeeds ys 1 seeds est (gain two 3)

def guess (l : List Nat) (z : Bool) :=
  if l.head?=some 1 ∨ (l.head?=some 0 ∧ z) then ((78:Int),(1:Int)) else (152,1)

theorem gains : gain one 3=78 ∧ gain two 3=152 := by decide

theorem twoSeeds : pair one two [true,false] ∧ pair (counted one) (counted two) [true,false] := by
  refine ⟨⟨guess,?_⟩,⟨fun l => guess (l.map Prod.fst),?_⟩⟩ <;>
    rw [gains.1,gains.2] <;>
    simp [one,two,succeeds,failures,draws,add,guess,counted,error,quarter]

theorem noThree (t : seeds.length=3) :
    ¬pair one two seeds ∧ ¬pair (counted one) (counted two) seeds := by
  have e : 5*gain one 3<3*gain two 3 := by rw [gains.1,gains.2];decide
  constructor
  · rintro ⟨_,p,q⟩
    exact obstruction (x:=0) (xs:=[1,1]) (ys:=[2,3]) t rfl rfl e p q
  rintro ⟨_,p,q⟩
  exact obstruction (x:=(0,3)) (xs:=[(1,2),(1,2)]) (ys:=[(2,1),(3,1)])
    t rfl rfl e p q

#print axioms twoSeeds
#print axioms noThree
end Seed
end Hall
end Occupancy
