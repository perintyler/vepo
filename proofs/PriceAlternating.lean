import PriceStable
namespace Occupancy
namespace Price
open Batch Envelope Envelope.Histogram
variable {X : Type} [DecidableEq X] {xs ys : List X}
  {k m : Nat} {f g : Row} {T : Int}

theorem sign (i : Nat) : (4: Int)*half i = 2*i-1+(-1:Int)^i := by
  have a : (-1:Int)^(2*(i/2))=1 := by
    rw [Int.pow_mul];simp [Int.one_pow]
  unfold half
  by_cases u : i%2=0
  · rw [← show i=2*(i/2) by omega] at a
    omega
  have b : (-1:Int)^i=(-1:Int)^(2*(i/2)+1) := congrArg _ (by omega : i=2*(i/2)+1)
  rw [b,Int.pow_succ,a]
  omega

theorem magnitudePair (k i : Nat) :
    4*(alt k i * half i) = 2*((i:Int)*alt k i) - alt k i + face k i := by
  have a : (-1:Int)^i * (-1:Int)^i=1 := by
    rw [← Int.pow_add,← Nat.two_mul,Int.pow_mul];simp [Int.one_pow]
  have c : alt k i * (-1:Int)^i = face k i := by
    unfold alt face
    rw [Int.mul_comm _ ((PairBound.bin k i):Int),Int.mul_assoc,a,Int.mul_one]
  rw [← Int.mul_assoc,Int.mul_comm 4,Int.mul_assoc,sign]
  grind

theorem alternating (n : Nat) : credit (n+2) (alt (n+2))=2^n := by
  have a : 4*credit (n+2) (alt (n+2))=2*mass (n+2) (alt (n+2))-
      sum (n+3) (alt (n+2))+sum (n+3) (face (n+2)) := by
    unfold credit mass
    rw [← times,← times,← sub,← plus]
    exact Occupancy.ext (fun i _ => magnitudePair _ i)
  have z : mass (n+2) (alt (n+2))=0 := by
    rw [← one _ 0,rowBlind _ _ _ (by omega)]
  rw [z,horizontal,show sum (n+3) (face (n+2))=2^(n+2) from rowSum _,Int.pow_succ,
    Int.pow_succ] at a
  simp at a
  omega

#print axioms alternating
end Price
end Occupancy
