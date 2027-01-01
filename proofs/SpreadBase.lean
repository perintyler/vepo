import PriceThree
namespace Occupancy
namespace Spread
open Batch Price Envelope Envelope.Histogram
variable {n k m t r : Nat} {f g : Row}

def mix (a : Nat) (f p : Row) : Row := fun i => (a:Int)*f i+p i

theorem weigh (a k : Nat) (f p : Row) :
    mass k (mix a f p) = a*mass k f+mass k p := by
  unfold mix
  rw [addMass]
  unfold mass
  simp only [Int.mul_left_comm _ (a:Int),times]

theorem value (a k : Nat) (f p : Row) :
    credit k (mix a f p) = a*credit k f+credit k p := by
  unfold mix credit
  simp only [Int.add_mul,Int.mul_assoc,plus,times]

theorem even (k i : Nat) : 2*(pos k i*half i)=(i:Int)*pos k i := by
  have e := sign i
  have z : (-1:Int)^i=1 ∨ (-1:Int)^i= -1 := by
    clear e
    induction i with
    | zero => exact Or.inl rfl
    | succ i ih => rw [Int.pow_succ];omega
  rcases z with u|u
  · have := show 2*half i=(i:Int) by omega
    rw [Int.mul_left_comm, this,Int.mul_comm]
  have q : pos k i=0 := by unfold pos alt;rw [u,Int.neg_mul,Int.one_mul];omega
  rw [q];simp

theorem base (k : Nat) : 2*credit k (pos k) = mass k (pos k) := by
  unfold credit mass
  rw [← times]
  exact Occupancy.ext (fun i _ => even _ i)

theorem delta (n : Nat) :
    credit (n+2) (pos (n+2))-credit (n+2) (neg (n+2))=2^n := by
  rw [← alternating]
  unfold credit
  rw [← sub,← (splitRows (n+2)).1]
  simp only [Int.sub_mul]

#print axioms base
#print axioms delta
end Spread
end Occupancy
