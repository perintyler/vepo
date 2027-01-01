import SpreadLimit
namespace Occupancy
namespace Spread
open Batch Price Envelope Envelope.Histogram
variable {n k m t r : Nat} {f g : Row}

def width (n m : Nat) := spread (m/block n * unit n) (m%block n)

theorem divide (m n : Nat) : m/block n * block n + m%block n=m := by
  rw [Nat.mul_comm,Nat.div_add_mod]

theorem rounding {a b c : Nat} (p : 2*a≤m) (q : 2*b≤m)
    (h : a=b+c*unit n) (l : c*block n ≤ 2*a) :
    Classes.packed m b ≤ Classes.packed m a + width n m := by
  have u := (Nat.le_div_iff_mul_le (nonzero n)).mpr (show c*block n≤m by omega)
  have e := divide m n
  unfold Classes.packed width spread
  rcases Nat.eq_or_lt_of_le u with rfl|v
  · split
    · have w : ∃ y, m/block n*block n = 2*y := by
        refine ⟨m/block n*((n+4)*2^(n+1)),?_⟩
        unfold block unit
        rw [Nat.pow_succ]
        grind
      obtain ⟨y,d⟩ := w
      have : m-2*a=1 := by omega
      omega
    omega
  have y := Nat.mul_le_mul_right (unit n) v
  rw [Nat.succ_mul] at y
  have := large n
  split <;> omega

theorem upper {xs ys : List Nat} (h : Bounded xs (n+4)) (g : Bounded ys (n+4))
    (a : xs.length=m) (b : ys.length=m)
    (w : ∀ i<n+4, occupancy xs i=occupancy ys i) :
    cost ys ≤ cost xs + width n m := by
  by_cases z : cost ys ≤ cost xs
  · omega
  have l : block n ≤ m := (boundary n m).mp
    ⟨xs,ys,a,b,h,g,w,fun u => z (Nat.le_of_eq u.symm)⟩
  have v : 3*(n+4)≤m := by
    rw [Nat.mul_comm]
    exact Nat.le_trans (Nat.mul_le_mul_left _ (by have := large n;omega : 3 ≤ unit n)) l
  have j := room xs 0
  have k := room ys 0
  rw [many h 0 (by omega),many g 0 (by omega),a,b] at z ⊢
  have d : Match (n+4) m (profile xs) (profile ys) (n+3) := by
    intro i r
    have x := matchesDraws h i
    have y := matchesDraws g i
    rw [a] at x
    rw [b] at y
    rw [x,y,w i (by omega)]
  let C := distinct (n+4) (profile ys)-distinct (n+4) (profile xs)
  have e : (pairs xs (unique xs):Int)-pairs ys (unique ys)=C*(unit n:Int) := by
    rw [← balance h,← balance g]
    simpa [C,unit] using change (n:=n+2) d
  have o : 0≤C := by
    apply Int.le_of_not_gt
    intro t
    have := Int.mul_nonpos_of_nonpos_of_nonneg (Int.le_of_lt t)
      (by omega : 0 ≤ (unit n : Int))
    unfold Classes.packed at z
    omega
  have p := valid h
  have q := valid g
  rw [a] at p
  rw [b] at q
  have u : (C.toNat:Int)=C := by omega
  have y := lower p q d u
  rw [balance h] at y
  apply rounding (c:=C.toNat) (by omega) (by omega) _ (by omega)
  rw [← u,← Int.natCast_mul] at e
  omega

#print axioms upper
end Spread
end Occupancy
