import Growth
namespace Groups

theorem adjacent {t i} (p : ∀ j, Slope t j) :
    (i+1)*(u t i+1) ≤ 2^t → (i+2)*u t (i+1)+2*u t i ≤ (i+2)*u t i := by
  cases i with
  | zero => simp [u]; omega
  | succ i =>
    intro a
    have z := p i a
    rw [Nat.add_mul (i+1) 2 (u t (i+1))]
    exact Nat.add_le_add_right z _

theorem gradient {k b c C : Nat} (l : 2≤k) (many : k*(k*k+1) ≤ C)
    (vol : k*c ≤ C+c) (small : k*(b+c+1) ≤ C*2)
    (prev : k*(c+1) ≤ C+(c+1) → k*b+2*c ≤ k*c) :
    k*(b+1) ≤ C ∧ (k+1)*b+c ≤ k*c := by
  rw [Nat.mul_add,Nat.mul_add,Nat.mul_one] at small
  have v : (k+1)*b+c ≤ k*c := by
    rw [Nat.add_mul,Nat.one_mul]
    by_cases d : k*(c+1) ≤ C+(c+1)
    · have h := prev d
      have r : b≤c := Nat.le_of_mul_le_mul_left (by omega : k*b≤k*c) (by omega)
      omega
    · have z : k*k≤c := by
        have y := Nat.le_of_mul_le_mul_left (by omega : k*(k*k+1)≤k*(c+1))
          (by omega : 0<k)
        omega
      rw [Nat.mul_add,Nat.mul_one] at d
      have lk : k ≤ k*k := by simpa using Nat.mul_le_mul_left k (show 1≤k by omega)
      have f : b+k ≤ c := Nat.le_of_mul_le_mul_left
        (by rw [Nat.mul_add]; omega : k*(b+k)≤k*c) (by omega)
      omega
  refine ⟨?_,v⟩
  rw [Nat.add_mul,Nat.one_mul] at v
  by_cases d : k≤b
  · rw [Nat.mul_add,Nat.mul_one]; omega
  · exact Nat.le_trans (Nat.mul_le_mul_left _ (by
      have := Nat.mul_le_mul_left k l
      omega : b+1≤k*k+1)) many

theorem slopeStep {t i} (ih : ∀ j, Slope t j) (high : (i+2)^6 ≤ 2^t) : Slope (t+1) i := by
  intro bad
  have eq := tight bad
  rw [eq,Nat.pow_succ] at bad
  have a := leaves t i
  have r := adjacent (i:=i) ih
  obtain ⟨d,e⟩ := gradient (k:=i+2) (by omega) (lots (by omega) high).2.1
    (by rw [Nat.succ_mul]; omega : (i+2)*u t i≤2^t+u t i) bad (by
      rw [Nat.succ_mul (i+1) (u t i+1)]
      intro x
      exact r (by omega))
  have f := ih i d
  have z := Nat.mul_le_mul_left (i+3) (forkBound t (i+1))
  rw [eq,Nat.mul_add]
  rw [Nat.mul_add] at z
  rw [Nat.succ_mul (i+1)] at e
  change (i+3)*u t (i+1) + u t i ≤ (i+1)*u t i + u t i at e
  change (i+3)*u (t+1) (i+2) ≤ (i+3)*u t (i+2)+(i+3)*u t (i+1) at z
  omega

theorem slope (t i : Nat) : Slope t i := by
  induction t generalizing i with
  | zero => intro _; simp [u]
  | succ t ih =>
    by_cases out : t < i
    · intro _
      rw [beyond (by omega : t+1 < i+2)]
      simp
    by_cases low : t+1 < 32
    · exact (early low (by omega : i≤t+1)).1
    intro bad
    by_cases cut : t+1 = 32
    · subst_vars
      have ht : t = 31 := by omega
      subst t
      have q : (i+2)^6 ≤ 2^31 := Nat.le_trans (Nat.pow_le_pow_left (by omega : i+2≤33) 6)
        (by decide)
      exact slopeStep ih q bad
    exact slopeStep ih (enough (by omega) (by omega)) bad
#print axioms slope
end Groups
