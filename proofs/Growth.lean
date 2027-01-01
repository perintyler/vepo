import Threshold
namespace Groups

theorem doubleSix {t : Nat} (b : 32 ≤ t) : (t+1+2)^6 ≤ (t+2)^6*2 := by
  have e := Nat.pow_le_pow_left (by omega : 9*(t+1+2) ≤ 10*(t+2)) 6
  rw [Nat.mul_pow,Nat.mul_pow] at e
  omega

theorem enough {t k : Nat} (b : 32 ≤ t) (s : k ≤ t+2) : k^6 ≤ 2^t := by
  apply Nat.le_trans (Nat.pow_le_pow_left s _)
  clear s
  obtain ⟨x,rfl⟩ := Nat.exists_eq_add_of_le b
  clear b
  induction x with
  | zero => decide
  | succ x ih =>
    rw [Nat.add_succ 32 x, Nat.pow_succ 2]
    exact Nat.le_trans (doubleSix (by omega : 32 ≤ 32+x)) (Nat.mul_le_mul_right 2 ih)

theorem lots {k C : Nat} (l : 2 ≤ k) (m : k^6 ≤ C) :
    k*k ≤ C ∧ k*(k*k+1) ≤ C ∧ k*k*(k-1)*(k*k+1) ≤ C := by
  have a := Nat.pow_le_pow_right (n:=k) (by omega) (by decide : 2 ≤ 6)
  have d : k*k+1 ≤ k^3 := by
    have p : 1≤k*k := Nat.mul_pos (by omega) (by omega)
    have e := Nat.mul_le_mul_left (k*k) l
    simp only [Nat.pow_succ,Nat.pow_zero,Nat.one_mul] at *
    omega
  have e := Nat.mul_le_mul_left k d
  have f := Nat.mul_le_mul (Nat.mul_le_mul_left (k*k) (Nat.sub_le k 1)) d
  have j := Nat.pow_le_pow_right (n:=k) (by omega) (by decide : 4 ≤ 6)
  simp only [Nat.pow_succ,Nat.pow_zero,Nat.one_mul,Nat.mul_assoc] at *
  omega
#print axioms enough
end Groups
