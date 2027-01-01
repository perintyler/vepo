import SpreadPad
namespace Occupancy
namespace Spread
open Batch Price Envelope Envelope.Histogram
variable {n k m t r : Nat} {f g : Row}

theorem attainRound {a b d : Nat} (v : 2*a≤m) (u : 2*b≤m)
    (h : a=b+d) (e : 2*a+r=m+2*twos r) :
    Classes.packed m b=Classes.packed m a + spread d r := by
  unfold Classes.packed spread
  unfold twos at e
  split <;> split at e <;> omega

theorem attain (n m : Nat) : ∃ xs ys : List Nat,
    xs.length=m ∧ ys.length=m ∧ Bounded xs (n+4) ∧ Bounded ys (n+4) ∧
    (∀ i<n+4, occupancy xs i=occupancy ys i) ∧ cost ys = cost xs + width n m := by
  let t := m/block n
  let r := m%block n
  have e : t*block n+r=m := divide m n
  have u : mass (n+4) (pos (n+4))=↑(block n) := by rw [volume];exact (tight _).1
  have v : mass (n+4) (neg (n+4))=↑(block n) := by rw [volume];exact (tight _).2
  obtain ⟨xs,a,p,l,x⟩ := realizeMix e u (fun i => by unfold pos;omega)
  by_cases z : t=0
  · have w : width n m=0 := by
      change spread (t*unit n) r=0
      rw [z,Nat.zero_mul]
      unfold spread;split <;> decide
    exact ⟨xs,xs,a,a,p,p,by simp,by rw [w,Nat.add_zero]⟩
  obtain ⟨ys,b,q,j,y⟩ := realizeMix e v (fun i => by unfold neg;omega)
  refine ⟨xs,ys,a,b,p,q,fun i s => ?_,?_⟩
  · rw [l,j,scaled n m t r i (by omega)]
  have f : 3*(n+4)≤m := by
    have s := Nat.le_mul_of_pos_left (block n) (Nat.pos_of_ne_zero z)
    rw [Nat.mul_comm]
    exact Nat.le_trans (Nat.mul_le_mul_left _ (by have := large n;omega : 3≤unit n))
      (by omega : block n≤m)
  rw [many p 0 (by omega),many q 0 (by omega),a,b]
  have := room xs 0
  have := room ys 0
  apply attainRound (by omega) (by omega)
  · have d : credit (n+4) (pos (n+4))-credit (n+4) (neg (n+4))=(unit n:Int) := by
      simpa [unit] using delta (n+2)
    have w := congrArg (fun i => (t:Int)*i) d
    rw [Int.mul_sub,← Int.natCast_mul] at w
    change _ = _ + t*unit n
    omega
  have w := congrArg (fun i => (t:Int)*i) (halfMass n)
  rw [Int.mul_left_comm,← Int.natCast_mul] at w
  change _ + r = _ + 2*twos r
  omega

#print axioms attain
end Spread
end Occupancy
