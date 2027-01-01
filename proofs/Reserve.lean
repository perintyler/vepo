import Slope
namespace Groups

theorem near {k a b A B C : Nat} (size : k*k ≤ C)
    (p : k*B≤C*2) (d : A≤a+b) (trigger : C*2<(k+1)*A+B)
    (prev : k*(b+1) ≤ C → (k+1)*a+b ≤ k*b) :
    k*(k*b)+C ≥ k*C := by
  by_cases z : k*(b+1)≤C
  · have f := prev z
    have j := Nat.mul_le_mul_left (k+1) d
    rw [Nat.mul_add, Nat.succ_mul k b] at j
    have h := Nat.mul_le_mul_left k (show C*2≤k*b+k*b+B by omega)
    rw [Nat.mul_add,Nat.mul_add,Nat.mul_comm C 2,Nat.mul_left_comm k 2] at h
    omega
  · have h := Nat.mul_le_mul_left k (show C≤k*(b+1) by omega)
    rw [Nat.mul_add k b, Nat.mul_one, Nat.mul_add] at h
    omega

theorem fullNext {k b c C : Nat} (l : 2≤k) (pos : 0<C) (a : k*(k*b)+C ≥ k*C)
    (p : k*c ≤ C+c) (prev : (k-1)*(c+1) ≤ C → k*b+2*c ≤ k*c) :
    C < (k-1)*(c+1) := by
  apply Nat.lt_of_not_ge
  intro bad
  have f := prev bad
  have h := Nat.mul_le_mul_left k (show k*b+c≤C by omega)
  rw [Nat.mul_add] at h
  have z := Nat.mul_le_mul_left k (show k*b+2*c≤C by omega)
  rw [Nat.mul_add,Nat.mul_left_comm k 2] at z
  have r := Nat.mul_le_mul_left k f
  rw [Nat.mul_add,Nat.mul_left_comm k 2] at r
  have w := Nat.mul_le_mul_left k (show 2*(k*c)≤C by omega)
  rw [Nat.mul_left_comm k 2] at w
  have v := Nat.mul_le_mul_right C l
  have g : 0<k*c := by
    by_cases u : k*c=0
    · have e : k*b=0 := by omega
      rw [e,Nat.mul_zero] at a
      omega
    omega
  omega

theorem combineSlack {k b c B C : Nat} (l : 2≤k) (m : k*k*(k-1)*(k*k+1)≤C)
    (a : k*(k*b)+C ≥ k*C) (p : k*B≤C*2) (d : C < (k-1)*(c+1)) :
    B+k*k ≤ b+c := by
  apply Nat.le_of_mul_le_mul_left (c:=k*k*(k-1)) _ (by
    exact Nat.mul_pos (Nat.mul_pos (by omega) (by omega)) (by omega))
  have j := Nat.mul_le_mul_left (k-1) a
  have r := Nat.mul_le_mul_left (k*k) (Nat.le_of_lt d)
  have h := Nat.mul_le_mul_left (k*(k-1)) p
  have e : k = (k-1).succ := by omega
  have g : (k-1)*C+C=k*C := by rw [← Nat.succ_mul,← e]
  have f : (k-1)*(k*C)+k*C=k*(k*C) := by rw [← Nat.succ_mul,← e]
  rw [Nat.mul_comm C 2,Nat.mul_left_comm _ 2 C, Nat.two_mul] at h
  simp only [Nat.mul_add,Nat.mul_one] at *
  simp only [Nat.mul_assoc,Nat.mul_left_comm,Nat.mul_comm] at *
  omega

theorem slack (t i : Nat) : Slack t i := by
  by_cases out : t < i
  · intro _ trigger
    rw [beyond (by omega : t+1 < i+2),beyond (by omega : t+1 < i+1)] at trigger
    simp at trigger
  by_cases low : t < 32
  · exact (early low (by omega : i≤t)).2
  intro _ trigger
  have z := lots (by omega : 2≤i+2) (enough (by omega : 32≤t) (by omega))
  have p := leaves (t+1) (i+1)
  rw [Nat.pow_succ] at p trigger
  have a := near (k:=i+2) z.1 p (forkBound t (i+1)) trigger (by
    intro bad
    rw [Nat.succ_mul (i+1) (u t (i+1))]
    exact Nat.add_le_add_right (slope t i bad) _)
  apply combineSlack (by omega : 2≤i+2) z.2.2 a p
  apply fullNext (by omega) (Nat.two_pow_pos _) a
  · rw [Nat.succ_mul]; exact Nat.add_le_add_right (leaves t i) _
  · exact adjacent (slope t)

#print axioms slack
end Groups
