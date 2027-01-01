import Std
namespace PairBound

def fact : Nat → Nat
  | 0 => 1
  | n+1 => (n+1)*fact n

def bin : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _+1 => 0
  | n+1, k+1 => bin n k + bin n (k+1)

def mid (q : Nat) := bin q (q/2)

theorem factPos (n) : 0<fact n := by
  induction n with
  | zero => decide
  | succ n ih => exact Nat.mul_pos (by omega) ih

theorem past {n k} (p : n<k) : bin n k=0 := by
  induction n generalizing k with
  | zero => cases k <;> first | omega | rfl
  | succ n ih =>
    cases k with
    | zero => omega
    | succ k => rw [bin, ih (by omega), ih (by omega)]

theorem corner (n) : bin n n=1 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [bin, past (by omega : n<n+1), ih]

theorem factorial (a b : Nat) : bin (a+b) a * (fact a * fact b) = fact (a+b) := by
  induction a generalizing b with
  | zero => simp [bin,fact]
  | succ a ih =>
    induction b with
    | zero => simp [corner,fact]
    | succ b j =>
      have x := ih (b+1)
      rw [fact.eq_2 b] at x
      rw [fact.eq_2 a] at j
      rw [Nat.add_succ,bin,Nat.add_mul,fact.eq_2 a,fact.eq_2 b,fact.eq_2 (a+1+b)]
      have e : a+1+b=a+(b+1) := by omega
      rw [e] at j ⊢
      calc
        _ = (a+1)*(bin (a+(b+1)) a * (fact a*((b+1)*fact b))) +
              (b+1)*(bin (a+(b+1)) (a+1)*((a+1)*fact a*fact b)) := by ac_rfl
        _ = _ := by rw [x,j,← Nat.add_mul,show a+1+(b+1)=a+(b+1)+1 by omega]

theorem factDiv {a n} (p : a≤n) : fact a ∣ fact n := by
  induction p with
  | refl => exact Nat.dvd_refl _
  | step _ ih => exact Nat.dvd_trans ih (Nat.dvd_mul_left _ _)

theorem identity {a b n} (e : a+b=n) : bin n a * (fact a*fact b)=fact n := by
  subst n; exact factorial _ _

theorem binPos {n a} (l : a≤n) : 0<bin n a := by
  have e := identity (show a+(n-a)=n by omega)
  by_cases z : bin n a=0
  · rw [z,Nat.zero_mul] at e; have := factPos n; omega
  omega

theorem balanced {a b n} (e : a+b=n) (s : a≤b) :
    fact (n/2) * fact (n-n/2) ≤ fact a * fact b := by
  induction b generalizing a with
  | zero =>
    have : a=0 := by omega
    subst a; subst n; decide
  | succ b ih =>
    by_cases d : a+1≤b
    · have z := ih (show a+1+b=n by omega) d
      rw [fact] at z
      rw [fact]
      exact Nat.le_trans z (by
        rw [Nat.mul_assoc,Nat.mul_left_comm (fact a)]
        exact Nat.mul_le_mul_right _ (by omega))
    · rw [show n/2=a by omega, show n-a=b+1 by omega]; exact Nat.le_refl _

theorem peak {n a b} (e : a+b=n) : bin n a ≤ mid n := by
  have f : fact (n/2)*fact (n-n/2) ≤ fact a * fact b := by
    by_cases l : a≤b
    · exact balanced e l
    · rw [Nat.mul_comm (fact a)]
      exact balanced (by omega) (by omega)
  apply Nat.le_of_mul_le_mul_right (c:=fact (n/2)*fact (n-n/2)) _
    (Nat.mul_pos (factPos _) (factPos _))
  unfold mid
  rw [identity (show n/2+(n-n/2)=n by omega),← identity e]
  exact Nat.mul_le_mul_left _ f

#print axioms peak
end PairBound
