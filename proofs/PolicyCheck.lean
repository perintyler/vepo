import PolicyAnswers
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

def loss (u : Int) (y : Int × Int) : Int :=
  if 0<y.2 ∧ 3*u*y.2≤4*y.1 ∧ 4*y.1≤5*u*y.2 then 0 else 1

def matrix (obs : I → List X) (t : I → Int) (n : Nat) (f g : Int)
    (i : I) (z : List X → Int × Int) :=
  f*((obs i).length:Int)^n-g*add (draws (obs i) n) (fun l => loss (t i) (z l))

theorem matrixEq (obs : I → List X) (t : I → Int) (n : Nat) (f g : Int) :
    matrix obs t n f g=pay obs (fun i => quarter (t i)) n f g := by
  have h (u : Int) (y : Int × Int) : loss u y=error (quarter u) y := by
    unfold loss error quarter
    split <;> rfl
  funext i z
  simp only [matrix,pay,h]

variable [DecidableEq X]

def check (is : List I) (obs : I → List X) (t : I → Int) (n : Nat) (f g : Int) :=
  decideGame is (policies is obs n (endpoint 0) (answers is t)) (matrix obs t n f g)

theorem checkLaw (is : List I) (obs : I → List X) (t : I → Int)
    (n : Nat) (f : Int) (h : 0≤g) :
    check is obs t n f g=true ↔ fits is obs (fun i => quarter (t i)) n f g := by
  rw [check,matrixEq,complete (endpoints is t) _ h]

theorem criterion (is : List I) (obs : I → List X) (t : I → Int)
    (n : Nat) (f : Int) (h : 0≤g) :
    check is obs t n f g=true ↔
      ∀ l, l⊆is → ∃ z, 0≤add l (fun i => matrix obs t n f g i z) := by
  rw [checkLaw _ _ _ _ _ h,matrixEq,minimax (endpoints is t) (endpoint 0) h]

#print axioms criterion
#print axioms checkLaw
end Tables
end Many

end Stop
end Marginal
end Occupancy
