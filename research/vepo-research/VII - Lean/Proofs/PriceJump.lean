import PriceAlternating
namespace Occupancy
namespace Price
open Batch Envelope Envelope.Histogram
variable {X : Type} [DecidableEq X] {xs ys : List X}
  {k m : Nat} {f g : Row} {T : Int}

theorem change {n : Nat} (h : Match (n+2) T f g (n+1)) :
    credit (n+2) f-credit (n+2) g=(distinct (n+2) g-distinct (n+2) f)*2^n := by
  rw [← alternating]
  unfold credit
  rw [← sub,← times]
  apply Occupancy.ext
  intro i t
  by_cases e : i=0
  · simp [e,half]
  rw [← Int.sub_mul,ambiguity h i (by omega) (by omega),Int.mul_assoc]

theorem gap {n : Nat} (h : Match (n+4) T f g (n+3)) (s : ¬Same (n+4) f g) :
    credit (n+4) f + 4 ≤ credit (n+4) g ∨ credit (n+4) g + 4 ≤ credit (n+4) f := by
  have b := change (n:=n+2) h
  rw [show n+2+2=n+4 by omega] at b
  have w : distinct (n+4) f≠distinct (n+4) g := fun u => s (withSize h u)
  have u : 4 ≤ (2:Int)^(n+2) := by
    rw [Int.pow_succ,Int.pow_succ]
    have z : 0 < (2:Int)^n := Int.pow_pos (by decide)
    omega
  by_cases p : distinct (n+4) f < distinct (n+4) g
  · have := Int.mul_le_mul_of_nonneg_right
      (show 1≤distinct (n+4) g-distinct (n+4) f by omega)
      (show 0≤(2:Int)^(n+2) by omega)
    rw [Int.one_mul] at this
    omega
  have := Int.mul_le_mul_of_nonneg_right
    (show distinct (n+4) g-distinct (n+4) f≤ -1 by omega)
    (show 0≤(2:Int)^(n+2) by omega)
  rw [Int.neg_mul,Int.one_mul] at this
  omega

theorem jump {n : Nat} (h : Bounded xs (n+4)) (g : Bounded ys (n+4))
    (e : xs.length=ys.length) (x : X)
    (b : Match (n+4) xs.length (profile xs) (profile ys) (n+3))
    (s : ¬Same (n+4) (profile xs) (profile ys)) : cost xs ≠ cost ys := by
  have v := valid g
  rw [← e] at v
  have l := floorMass (valid h) v b s
  have u : 3*(n+4) ≤ xs.length := by
    have c : 3 ≤ 2^(n+2) := by
      have := Nat.pow_le_pow_right (by decide : 0<2) (show 2≤n+2 by omega)
      omega
    have : (n+4)*2^(n+2) ≤ xs.length := by
      rw [← Int.ofNat_le]
      simpa [threshold,Int.add_assoc] using l
    have := Nat.mul_le_mul_left (n+4) c
    omega
  have z := gap b s
  rw [balance h,balance g] at z
  have := room xs x
  have := room ys x
  rw [many h x u,many g x (by omega)]
  unfold Classes.packed
  omega

#print axioms jump
end Price
end Occupancy
