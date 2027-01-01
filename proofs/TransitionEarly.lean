import TransitionPair
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

theorem fourth (t : 64≤T) :
    lo T 2 b ^ 4 ≤ lo T 4 b * (hi T b)^3 := by
  let y := T-2
  have h : y^4 ≤ (T-4)*(T-1)^3 := by
    unfold y
    obtain ⟨z,rfl⟩ := Nat.exists_eq_add_of_le t
    rw [show 64+z-2=z+62 by omega,show 64+z-1=z+63 by omega,show 64+z-4=z+60 by omega]
    have : (z+60)*(z+63)^3=(z+62)^4 + (z^3 + 183*z^2 + 11155*z + 226484) := by grind
    rw [this];omega
  have z := Nat.pow_le_pow_left h b
  rw [Nat.mul_pow,Nat.pow_right_comm,Nat.pow_right_comm (T-1)] at z
  simpa only [lo,hi,y,Int.natCast_pow,Int.natCast_mul] using Int.ofNat_le.mpr z

theorem early (t : 64≤T) (w : ¬late T b) :
    hi T b ≤ 16777216*lo T 4 b := by
  have m : 0<hi T b := Int.pow_pos (by omega)
  have a := power (Int.le_of_lt m) (show hi T b≤64*lo T 2 b by unfold late at w;omega) 4
  have q := fourth (b:=b) t
  apply Int.le_of_mul_le_mul_right (a:=(hi T b)^3) _ (Int.pow_pos m)
  grind

#print axioms early
end Transition
end Marginal
end Occupancy
