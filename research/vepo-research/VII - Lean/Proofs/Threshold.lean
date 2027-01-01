import Crossing
namespace Groups

theorem leaves (t i : Nat) : (i+1)*u t i ≤ 2^t := by
  cases i with
  | zero => simp [u]
  | succ i =>
    cases t with
    | zero => simp [u]
    | succ t =>
      rw [Nat.mul_comm, u]
      exact (Nat.le_div_iff_mul_le (by omega)).mp (Nat.min_le_left _ _)

theorem beyond {t i : Nat} (h : t < i) : u t i = 0 := by
  induction t generalizing i with
  | zero => cases i <;> first | omega | simp [u]
  | succ t ih =>
    cases i with
    | zero => omega
    | succ i => rw [u, ih (i:=i+1) (by omega), ih (i:=i) (by omega)]; simp

theorem forkBound (t i : Nat) : u (t+1) (i+1) ≤ u t (i+1)+u t i := by
  rw [u]; exact Nat.min_le_right _ _

theorem tight {t i} (d : (i+2)*(u (t+1) (i+1)+1) ≤ 2^(t+1)) :
    u (t+1) (i+1) = u t (i+1)+u t i := by
  rw [Nat.mul_comm] at d
  have e := (Nat.le_div_iff_mul_le (by omega : 0<i+2)).mpr d
  rw [u] at e ⊢
  omega

def Slope (t i : Nat) : Prop :=
  (i+2)*(u t (i+1)+1) ≤ 2^t → (i+3)*u t (i+2) ≤ (i+1)*u t (i+1)

def Slack (t i : Nat) : Prop :=
  12 < t+1 → 2^(t+1)<(i+3)*u (t+1) (i+2)+u (t+1) (i+1) →
    u (t+1) (i+1)+(i+2)*(i+2)≤u t (i+1)+u t i

def scan (f : Nat → Bool) : Nat → Bool
  | 0 => true
  | n+1 => f n && scan f n

theorem checked {f n} (a : scan f n=true) {i} (b : i<n) : f i=true := by
  induction n with
  | zero => omega
  | succ n ih =>
    simp only [scan,Bool.and_eq_true] at a
    by_cases e : i=n
    · exact e.symm ▸ a.1
    · exact ih a.2 (by omega)

def testLayer (t i : Nat) : Bool :=
  @decide (Slope t i ∧ Slack t i) (by unfold Slope Slack; infer_instance)

set_option maxHeartbeats 3000000 in
theorem firstLayers : scan (fun t => scan (testLayer t) (t+1)) 32=true := by decide +kernel

theorem early {t i} (ht : t<32) (hi : i≤t) : Slope t i ∧ Slack t i := by
  have z := checked (checked firstLayers ht) (Nat.lt_succ_of_le hi)
  unfold testLayer at z
  exact @of_decide_eq_true _ (by unfold Slope Slack; infer_instance) z

#print axioms firstLayers
end Groups
