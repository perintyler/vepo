import RareMenuLaw
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

theorem multiply (xs : List X) (w : X → Int) (a : Int) :
    add xs (fun x => a*w x)=a*add xs w := by
  induction xs with
  | nil => simp [add]
  | cons x xs ih => rw [add,add,ih,Int.mul_add]

def sq (w : X → Int) (x : X) := w x*w x

def center (xs : List X) (w : X → Int) (x : X) :=
  (xs.length:Int)*w x-add xs w

theorem zero (xs : List X) (w : X → Int) : add xs (center xs w)=0 := by
  unfold center
  rw [addSub,multiply,constant,Int.sub_self]

theorem square (xs : List X) (w : X → Int) :
    add xs (sq (center xs w))=
      xs.length*((xs.length:Int)*add xs (sq w)-add xs w*add xs w) := by
  have e : sq (center xs w)=(fun x => (xs.length:Int)*xs.length*sq w x -
      (2*xs.length*add xs w)*w x + (add xs w*add xs w)) := by
    funext x
    unfold sq center
    grind
  rw [e,addBoth,addSub,multiply,multiply,constant]
  grind

theorem translated (h : add xs w=0) (a : Int) :
    add xs (fun x => (w x+a)*(w x+a))=add xs (sq w)+(xs.length:Int)*(a*a) := by
  have e : (fun x => (w x+a)*(w x+a))=(fun x => sq w x+2*a*w x+a*a) := by
    funext x;unfold sq;grind
  rw [e,addBoth,addBoth,multiply,h,constant]
  simp

#print axioms square
#print axioms translated
end Mean
end Marginal
end Occupancy
