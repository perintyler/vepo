import Moments
namespace Occupancy
open PairBound
variable {n k b : Nat} {T : Int} {f g : Row}

def alt (n i : Nat) : Int := (-1)^i * bin n i

theorem pascal (n : Nat) (i : Nat) :
    alt (n+1) (i+1)=alt n (i+1)-alt n i := by
  unfold alt
  rw [bin,Int.pow_succ,Int.natCast_add]
  grind

theorem horizontal (n : Nat) :
    sum (n+1) (alt n)=if n=0 then 1 else 0 := by
  cases n with
  | zero => rfl
  | succ n =>
    rw [shift]
    have e : (fun i => alt (n+1) (i+1))=
        (fun i => alt n (i+1)-alt n i) := funext (pascal n)
    rw [e,sub,← show sum (n+2) (alt n)=sum (n+1) (alt n) by
      rw [sum]; simp [alt,past (show n<n+1 by omega)]]
    rw [shift (n+1) (alt n)]
    have l : alt n 0=1 := by simp [alt,bin]
    have p : alt (n+1) 0=1 := by simp [alt,bin]
    simp [p,l]; omega

theorem rowSum (n : Nat) : sum (n+1) (fun i => (bin n i : Int))=2^n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    let f : Row := fun i => bin n i
    have p : sum (n+2) f=2^n := by
      rw [sum]
      change sum (n+1) f+↑(bin n (n+1))=_
      rw [past (by omega : n<n+1)]
      simpa [f] using ih
    have plus (m) (u v : Row) : sum m (fun i => u i+v i)=sum m u+sum m v := by
      induction m <;> simp_all only [sum] <;> omega
    rw [shift]
    have e : (fun i => (bin (n+1) (i+1) : Int))=fun i => f i+f (i+1) := by
      funext i; simp [f,bin]
    rw [e,plus,Int.pow_succ]
    rw [shift] at p
    have d : f 0=1 := by simp [f,bin]
    change sum (n+1) f=_ at ih
    rw [bin,Int.natCast_one]
    omega

theorem mark (n i : Nat) : (i+1)*bin (n+1) (i+1)=(n+1)*bin n i := by
  by_cases h : n<i
  · rw [past (by omega : n+1<i+1),past h]; simp
  let b := n-i
  have l := identity (show i+b=n by unfold b; omega)
  have r := identity (show i+1+b=n+1 by unfold b; omega)
  rw [fact.eq_2 i,fact.eq_2 n] at r
  apply Nat.eq_of_mul_eq_mul_right (Nat.mul_pos (factPos i) (factPos b))
  rw [Nat.mul_assoc (n+1),l,←r]
  ac_rfl

theorem derivative (n i : Nat) :
    ((i:Int)+1)*alt (n+1) (i+1)= -((n:Int)+1)*alt n i := by
  have e := congrArg Int.ofNat (mark n i)
  change (↑((i+1)*bin (n+1) (i+1)):Int)=↑((n+1)*bin n i) at e
  simp only [Int.natCast_mul,Int.natCast_add,Int.natCast_one] at e
  unfold alt
  rw [Int.pow_succ]
  grind
#print axioms derivative
end Occupancy
