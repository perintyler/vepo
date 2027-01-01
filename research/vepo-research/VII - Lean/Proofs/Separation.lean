import Histogram
namespace Occupancy
namespace Single
variable {T b j m : Nat} {f : Row}

def Enough (T b : Nat) := (T/2+1)*(T-1)^b<T^b
def base (T b i : Nat) : Int := ((T-i)^b : Nat)

theorem nonnegative (T b i : Nat) : 0≤base T b i := Int.natCast_nonneg _

theorem falls {i j : Nat} (p : i≤j) : base T b j≤base T b i :=
  Int.ofNat_le.mpr (Nat.pow_le_pow_left (by omega) _)

theorem next (a : Enough T b) (p : j<T) :
    ((↑(T/2):Int)+1)*base T b (j+1)<base T b j := by
  have u : T*(T-(j+1)) ≤ (T-1)*(T-j) := by
    have e : (T-1)+1=T := by omega
    have w : T-(j+1)+1=T-j := by omega
    calc
      _ = (T-1+1)*(T-(j+1)) := by rw [e]
      _ ≤ (T-1)*(T-(j+1)+1) := by rw [Nat.succ_mul,Nat.mul_succ]; omega
      _ = _ := by rw [w]
  have z := Nat.pow_le_pow_left u b
  rw [Nat.mul_pow,Nat.mul_pow] at z
  have r : (T/2+1)*(T-(j+1))^b<(T-j)^b := by
    apply Nat.lt_of_mul_lt_mul_right (a:=T^b)
    calc
      _ = (T/2+1)*(T^b*(T-(j+1))^b) := by ac_rfl
      _ ≤ (T/2+1)*((T-1)^b*(T-j)^b) := Nat.mul_le_mul_left _ z
      _ = ((T/2+1)*(T-1)^b)*(T-j)^b := by ac_rfl
      _ < T^b*(T-j)^b := Nat.mul_lt_mul_of_pos_right a (Nat.pow_pos (by omega))
      _ = _ := by ac_rfl
  simpa only [Int.natCast_mul,Int.natCast_add,Int.natCast_one,base] using Int.ofNat_lt.mpr r

theorem twice (T : Nat) (p : 0<T) : 2*(T-1)^T ≤ T^T := by
  by_cases a : T=1
  · subst T; decide
  let d := T-1
  have e : d+1=T := by unfold d; omega
  have step (n : Nat) : (d+n)*d^n≤T^n*d := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [Nat.pow_succ,Nat.pow_succ]
      calc
        _ = ((d+n+1)*d)*d^n := by ac_rfl
        _ ≤ (T*(d+n))*d^n := by
          apply Nat.mul_le_mul_right
          rw [← e,Nat.succ_mul,Nat.succ_mul,Nat.mul_comm (d+n) d]
          omega
        _ = T*((d+n)*d^n) := by ac_rfl
        _ ≤ T*(T^n*d) := Nat.mul_le_mul_left T ih
        _ = _ := by ac_rfl
  apply Nat.le_of_mul_le_mul_right _ (show 0<d by omega)
  calc
    _ = (2*d)*d^T := by unfold d; ac_rfl
    _ ≤ (d+T)*d^T := Nat.mul_le_mul_right _ (by omega)
    _ ≤ _ := step _

theorem large (p : 0<T) (a : T/2+1 < 2^m) (s : T*m≤b) : Enough T b := by
  have l := Nat.pow_le_pow_left (twice T p) m
  rw [Nat.mul_pow,← Nat.pow_mul,← Nat.pow_mul] at l
  unfold Enough
  generalize h : b-T*m = r
  rw [show b=T*m+r by omega,Nat.pow_add,Nat.pow_add]
  calc
    _ ≤ ((T/2+1)*(T-1)^(T*m))*T^r := by
      rw [Nat.mul_assoc]; exact Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (by omega) _))
    _ < T^(T*m)*T^r := by
      apply Nat.mul_lt_mul_of_pos_right _ (Nat.pow_pos p)
      by_cases e : (T-1)^(T*m)=0
      · rw [e,Nat.mul_zero]; exact Nat.pow_pos p
      exact Nat.lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_right a (by omega)) l
#print axioms large
end Single
end Occupancy
