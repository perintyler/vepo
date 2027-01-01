import SpreadBase
namespace Occupancy
namespace Spread
open Batch Price Envelope Envelope.Histogram
variable {n k m t r : Nat} {f g : Row}

def unit (n : Nat) := 2^(n+2)
def block (n : Nat) := (n+4)*unit n
def spread (d r : Nat) := if r=1 then (d+1)/3 else (d+2)/3

theorem large (n : Nat) : 4≤unit n := by
  exact Nat.pow_le_pow_right (by decide : 0<2) (show 2≤n+2 by omega)

theorem nonzero (n : Nat) : 0<block n :=
  Nat.mul_pos (by omega) (by have := large n;omega)

theorem volume (n : Nat) : (block n : Int)=threshold (n+2) := by
  simp [block,unit,threshold,Int.add_assoc]

theorem halfMass (n : Nat) : 2*credit (n+4) (pos (n+4)) = ↑(block n) := by
  rw [base,volume]
  exact (tight (n+2)).1

theorem lower {c : Nat} (p : Valid (n+4) m f) (q : Valid (n+4) m g)
    (h : Match (n+4) m f g (n+3)) (u : (c:Int)=distinct (n+4) g-distinct (n+4) f) :
    (↑(c*block n) : Int) ≤ 2*credit (n+4) f := by
  rw [Int.natCast_mul,← halfMass,Int.mul_left_comm]
  apply Int.mul_le_mul_of_nonneg_left _ (by decide)
  unfold credit
  rw [← times]
  apply Occupancy.mono
  intro i l
  rw [← Int.mul_assoc]
  by_cases z : i=0
  · simp [z,half]
  apply Int.mul_le_mul_of_nonneg_right _ (by unfold half;omega)
  have v := ambiguity h i (by omega) (by omega)
  rw [show n+3+1=n+4 by omega,← u] at v
  unfold pos
  have := p.1 i (by omega)
  have := q.1 i (by omega)
  rcases Int.le_total (alt (n+4) i) 0 with a|a
  · rw [show max (alt (n+4) i) 0=0 by omega,Int.mul_zero];omega
  rw [show max (alt (n+4) i) 0=alt (n+4) i by omega];omega

#print axioms lower
end Spread
end Occupancy
