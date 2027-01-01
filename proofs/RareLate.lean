import RareGap
import Separation
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Rare
variable {m i : Nat} {us vs : List Nat}

def late (T b : Nat) := ∃ j : Nat, 2*T≤2^j ∧ (T-1)*j≤b

theorem largeRatio (p : 2≤T) (w : late T b) :
    2*(T:Int)*((T:Int)-2)^b≤((T:Int)-1)^b := by
  obtain ⟨j,u,h⟩ := w
  have a := Nat.pow_le_pow_left (Single.twice (T-1) (by omega)) j
  rw [Nat.mul_pow,← Nat.pow_mul,← Nat.pow_mul] at a
  obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le h
  have y : 2*T*(T-2)^((T-1)*j+n)≤(T-1)^((T-1)*j+n) := by
    rw [Nat.pow_add,Nat.pow_add,← Nat.mul_assoc]
    exact Nat.mul_le_mul (Nat.le_trans (Nat.mul_le_mul_right _ u) a)
      (Nat.pow_le_pow_left (by omega) _)
  have z := Int.ofNat_le.mpr y
  simp only [Int.natCast_mul,Int.natCast_pow,Int.natCast_sub p,
    Int.natCast_sub (show 1≤T by omega)] at z
  exact z

theorem conflict (w : late (2*m+10) b) :
    5*gain (twins m++left) b<3*gain (twins m++right) b := by
  have z := largeRatio (by omega) w
  rw [Int.mul_assoc] at z
  have t := crowded m b
  have u := (lone m b).2
  have p : 0<(((2*m+10:Nat):Int)-1)^b := Int.pow_pos (by omega)
  omega

theorem hard {seeds : List Z} {estimate : List (Record Nat) → Z → Int × Int}
    (w : late (2*m+10) b) (p : 0<seeds.length)
    (u : succeeds (report (twins m++left)) n seeds estimate (gain (twins m++left) b))
    (v : succeeds (report (twins m++right)) n seeds estimate (gain (twins m++right) b)) :
    2*m+10≤30*n := by
  have h := sampleLaw (separateLeft m) (separateRight m) (conflict w) rfl
    (by rw [show left.length=10 from rfl];omega) p u v
  rw [size,show left.length=10 from rfl] at h
  omega

#print axioms conflict
#print axioms hard
end Rare
end Marginal
end Occupancy
