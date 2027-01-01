import TransitionValue
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

def late (T b : Nat) := 64*lo T 2 b≤hi T b

structure Design (T b m j d : Nat) : Prop where
  common : 0<m
  few : j≤3
  many : 0<d
  mass : 4*m+3*j+10*d=T
  large : 4*(T:Int)*lo T 4 b≤d*hi T b
  small : (d:Int)*hi T b≤4*(T:Int)*lo T 4 b+hi T b

theorem conflict (t : 64≤T) (w : late T b) (h : Design T b m j d) :
    5*gain (world m j d low) b<3*gain (world m j d high) b := by
  have a := identity h.common h.mass
  rw [compute a.1,compute a.2.1,lowPrice,highPrice]
  have z := h.mass
  have r := h.few
  have s := h.many
  have e := Int.mul_le_mul_of_nonneg_right
    (show 4*(m:Int)+4*d≤T by omega) (pos T 4 b)
  have g := Int.mul_le_mul_of_nonneg_right (show 3*(j:Int)≤9*d by omega) (pos T 3 b)
  have u := Int.mul_le_mul_of_nonneg_left (falls (T:=T) (b:=b) (show 2≤3 by decide))
    (Int.natCast_nonneg d)
  have i := Int.mul_le_mul_of_nonneg_left w (Int.natCast_nonneg d)
  have p : 0<(d:Int)*hi T b := Int.mul_pos (by omega) (Int.pow_pos (by omega))
  have k := h.large
  have l := Int.mul_nonneg (Int.natCast_nonneg m) (pos T 4 b)
  have o := Int.mul_nonneg (Int.natCast_nonneg j) (pos T 3 b)
  have n := Int.mul_nonneg (Int.natCast_nonneg d) (pos T 3 b)
  grind

#print axioms conflict
end Transition
end Marginal
end Occupancy
