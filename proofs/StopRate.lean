import StopPair
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

open Transition Mean.Ratio BinaryMenu
variable {j m k' : Nat}

theorem expectedRate (t : 64≤T) (h : Design T b m j k') (w : 0<d) (u : 0≤r)
    (e : (T:Int)*d≤3*((10*k':Nat):Int)*r) :
    (level T b:Int)*d≤240*r := by
  by_cases v : (T:Int)*d≤60*r
  · have a : level T b≤T := Nat.min_le_left _ _
    have := Int.mul_le_mul_of_nonneg_right (Int.ofNat_le.mpr a) (Int.le_of_lt w)
    omega
  have p : 0≤hi T b := Transition.pos T 1 b
  have q := Int.mul_le_mul_of_nonneg_left h.small u
  have y := Int.mul_le_mul_of_nonneg_right e p
  have z := Int.mul_le_mul_of_nonneg_right (show 60*r≤T*d by omega) p
  have i : hi T b*d≤240*r*lo T 4 b := by
    apply Int.le_of_mul_le_mul_left (a:=(T:Int)) _ (by omega)
    rw [Int.natCast_mul,show ((10:Nat):Int)=10 from rfl] at y
    grind
  have a : (level T b:Int)*lo T 4 b≤hi T b :=
    Int.le_trans (Int.mul_le_mul_of_nonneg_right (Int.ofNat_le.mpr (Nat.min_le_right _ _))
      (Transition.pos _ _ _)) (floor t).2.1
  apply Int.le_of_mul_le_mul_right (a:=lo T 4 b) _ (Int.pow_pos (by omega))
  have := Int.mul_le_mul_of_nonneg_right a (Int.le_of_lt w)
  grind

#print axioms expectedRate
end Stop
end Marginal
end Occupancy
