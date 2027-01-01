import Histogram
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

variable [DecidableEq X]

def weight (xs : List X) (b : Nat) (x : X) :=
  ((xs.length:Int)-xs.count x)^b

def gain (xs : List X) (b : Nat) := add xs (weight xs b)

theorem increment (x : X) (ys : List X) :
    ((Cache.pack id (x::ys)).length:Int)=(Cache.pack id ys).length+miss x ys := by
  rw [Cache.pack]
  dsimp only [id]
  split
  · rename_i h
    have m := (member ys x).mp h
    simp [miss,m]
  rename_i h
  have m := mt (member ys x).mpr h
  simp [miss,m]

theorem gainLaw (xs : List X) (b : Nat) :
    occupancy xs (b+1)-(xs.length:Int)*occupancy xs b=gain xs b := by
  unfold occupancy gain
  rw [factor,addExt (g:=fun x => occupancy xs b+weight xs b x) (by
    intro x _
    simp only [increment,addBoth,absent,occupancy,weight]),addBoth,constant]
  unfold occupancy
  omega

#print axioms gainLaw
end Marginal
end Occupancy
