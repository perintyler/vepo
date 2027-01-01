import Threshold
namespace Groups

theorem rises (t i : Nat) : u t i ≤ u (t+1) i := by
  have v := leaves t i
  cases i with
  | zero => simp [u,Nat.pow_succ]; omega
  | succ i =>
    rw [u]
    apply Nat.le_min.mpr
    refine ⟨(Nat.le_div_iff_mul_le (by omega)).mpr ?_,Nat.le_add_right _ _⟩
    rw [Nat.mul_comm,Nat.pow_succ]
    exact Nat.le_trans v (by omega)

theorem taller {s t} (h : s≤t) (i : Nat) : u s i ≤ u t i := by
  induction h with
  | refl => exact Nat.le_refl _
  | step _ ih => exact Nat.le_trans ih (rises _ _)

theorem tip (i : Nat) : u i i=1 := by
  induction i with
  | zero => rfl
  | succ i ih =>
    have r : i+2≤2^(i+1) := Nat.lt_two_pow_self
    rw [u,beyond (by omega : i<i+1),ih,Nat.zero_add]
    exact Nat.min_eq_right ((Nat.le_div_iff_mul_le (by omega)).mpr (by simpa using r))

theorem edge (i : Nat) : u (i+1) i ≤ i+2 := by
  induction i with
  | zero => decide
  | succ i ih =>
    have z := forkBound (i+1) i
    rw [tip] at z
    omega

theorem secondEdge (i : Nat) : u (i+2) i ≤ (i+1)*(i+1)+3 := by
  induction i with
  | zero => decide
  | succ i ih =>
    have z := forkBound (i+2) i
    have e := edge (i+1)
    rw [Nat.succ_mul, Nat.mul_succ]
    simp only [Nat.add_assoc,Nat.reduceAdd] at *
    omega

theorem tiny {t i} (s : t≤i+3) :
    u t (i+2) + u t (i+1) ≤ (i+3)*(i+3) := by
  have z := Nat.le_trans (taller s _) (edge (i+2))
  have f := Nat.le_trans (taller s _) (secondEdge (i+1))
  cases i with
  | zero =>
    have a := taller s 2
    have b := taller s 1
    exact Nat.le_trans (Nat.add_le_add a b) (by decide)
  | succ i =>
    by_cases b : i=0
    · subst i
      exact Nat.le_trans (Nat.add_le_add (taller s _) (taller s _)) (by decide)
    simp only [Nat.add_assoc,Nat.reduceAdd] at *
    rw [Nat.succ_mul,Nat.mul_succ]
    omega

theorem exponential (i : Nat) : 2*((i+3)*(i+3)-1) ≤ 2^(i+4) := by
  induction i with
  | zero => decide
  | succ i ih =>
    change 2*((i+4)*(i+4)-1) ≤ 2^((i+4)+1)
    rw [Nat.pow_succ 2 (i+4),Nat.succ_mul (i+3) (i+4),Nat.mul_succ (i+3) (i+3)]
    have a := Nat.mul_le_mul_left (i+3) (show 3≤i+3 by omega)
    omega

theorem edgeLow (i : Nat) : i+2 ≤ u (i+3) (i+2) := by
  induction i with
  | zero => decide
  | succ i ih =>
    rw [u,tip]
    apply Nat.le_min.mpr
    refine ⟨(Nat.le_div_iff_mul_le (by omega)).mpr ?_,by omega⟩
    have a := exponential i
    change (i+3)*(i+4) ≤ 2^(i+4)
    rw [Nat.mul_succ (i+3) (i+3)]
    have e := Nat.mul_le_mul_left (i+3) (show 3≤i+3 by omega)
    omega

#print axioms tiny
#print axioms edgeLow
end Groups
