import SlotLoss
namespace Obstructions
namespace Quota

noncomputable def size (s : Mask) := cost (fun _ => 1) s
def rest (s : Mask) : Mask := fun i => ¬s i

variable {k i j : Nat} {s : Mask}

open Classical in
theorem tick (s : Mask) (i : Nat) :
    size s (i+1) = size s i + if s i then 1 else 0 := by
  simp only [size,cost]

theorem growing (h : i ≤ j) : size s i ≤ size s j := by
  induction h with
  | refl => exact Nat.le_refl _
  | step _ ih => rw [tick]; omega

theorem increase (l : i < j) (h : s i) : size s i < size s j := by
  have a := growing (s:=s) (i:=i+1) (j:=j) l
  rw [tick] at a
  simp [h] at a
  omega

theorem sum (s : Mask) (k : Nat) : size s k + size (rest s) k = k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [tick,tick]
    by_cases a : s k <;> simp [rest,a] <;> omega

abbrev Task (n k : Nat) := Fin n × Fin (k+1)

def before {n k : Nat} (p q : Task n k) :=
  p.1 < q.1 ∨ (p.1 = q.1 ∧ q.2 ≤ p.2)

def accepts {n k : Nat} (q : Task n k) (i : Nat) := q.2.val ≠ i

variable {n : Nat}

theorem ordered : Resident.Order (before (n:=n) (k:=k)) := by
  unfold Resident.Order before
  constructor <;> intros <;> omega

theorem total (p q : Task n k) : before p q ∨ before q p := by
  unfold before
  omega

theorem separated (p q : Task n k) (h : before p q) (g : before q p) : p = q := by
  unfold before at *
  apply Prod.ext <;> omega

theorem atMost {x : Nat → Task n k} (c : Chain before k x)
    (a : ∀ i, i < k → s i → (x i).2.val = i) :
    size s k ≤ n := by
  have bound (j : Nat) (l : j ≤ k) : size s j ≤ n ∧
      ∀ i, j ≤ i → i < k → s i → size s j ≤ (x i).1.val := by
    induction j with
    | zero =>
      change 0 ≤ n ∧ ∀ i, 0 ≤ i → i < k → s i → 0 ≤ (x i).1.val
      exact ⟨by omega,fun _ _ _ _ => Nat.zero_le _⟩
    | succ j ih =>
      obtain ⟨b,r⟩ := ih (by omega)
      rw [tick]
      by_cases m : s j
      · have z := r j (by omega) l m
        simp only [m,↓reduceIte]
        refine ⟨by omega,fun i g h u => ?_⟩
        have d := c j i (by omega) h
        unfold before at d
        have := a j l m
        have := a i h u
        omega
      · simp only [m,↓reduceIte,Nat.add_zero]
        exact ⟨b,fun i g => r i (by omega)⟩
  exact (bound k (by omega)).1

#print axioms atMost
end Quota
end Obstructions
