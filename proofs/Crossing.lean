import Pack
namespace Groups

/-- u t k is the bound for group size k+1. -/
def u : Nat → Nat → Nat
  | t, 0 => 2^t
  | 0, _+1 => 0
  | t+1, k+1 => min (2^(t+1)/(k+2)) (u t (k+1) + u t k)

def big (k : Nat) : List Nat → Nat
  | [] => 0
  | i::is => (if k < i then 1 else 0) + big k is

variable {t k : Nat} {xs ys zs : List Nat}

theorem budget (k : Nat) (xs : List Nat) : big k xs * (k+1) ≤ xs.sum := by
  induction xs with
  | nil => simp [big]
  | cons x xs ih =>
    rw [big,List.sum_cons,Nat.add_mul]
    split <;> simp only [Nat.one_mul,Nat.zero_mul] <;> omega

theorem parts (q : Cut xs ys zs) (k : Nat) :
    big (k+1) xs ≤ big (k+1) ys + big k zs := by
  induction q with
  | nil => simp [big]
  | left _ ih | right _ ih | peel _ ih =>
    simp only [big]; grind

theorem bound (p : Plan t xs) (k : Nat) : big k xs ≤ u t k := by
  induction p generalizing k with
  | @stop xs m =>
    have c := budget k xs
    cases k with
    | zero => simpa [u] using Nat.le_trans c m
    | succ k =>
      rw [u]
      rw [Nat.mul_succ,Nat.mul_succ] at c
      omega
  | @ask t xs ys zs a s e l r =>
    have c := Nat.le_trans (budget k xs) (volume (.ask a s e))
    cases k with
    | zero => simpa [u] using c
    | succ k =>
      rw [u]
      exact Nat.le_min.mpr ⟨(Nat.le_div_iff_mul_le (by omega)).mpr c,
        Nat.le_trans (parts a k) (Nat.add_le_add (l (k+1)) (r k))⟩

theorem uniform {g} (p : Pack t (k+1) g 0) : g ≤ u t k := by
  have z := bound p k
  have e : ∀ n, big k (List.replicate n (k+1))=n := by
    intro n
    induction n with
    | zero => rfl
    | succ _ ih => simp [List.replicate_succ,big,ih,Nat.add_comm]
  simpa [block,e] using z

theorem five : Pack 5 4 8 0 ∧ u 5 3 = 8 := by
  have n : Pack 2 1 4 0 := base (by decide) (by decide) (by decide)
  have a : Pack 3 2 4 0 := step (y:=0) (x:=4) (e:=0) (by decide) (by decide)
    (by decide) (base (by decide) (by decide) (by decide)) n (by decide)
  have f : Pack 0 1 1 0 := base (by decide) (by decide) (by decide)
  have j : Pack 1 2 1 0 := step (y:=0) (x:=1) (e:=0) (by decide) (by decide)
    (by decide) (base (by decide) (by decide) (by decide)) f (by decide)
  have l : Pack 2 3 1 0 := step (y:=0) (x:=1) (e:=0) (by decide) (by decide)
    (by decide) (base (by decide) (by decide) (by decide)) j (by decide)
  have m : Pack 3 4 1 0 := step (y:=0) (x:=1) (e:=0) (by decide) (by decide)
    (by decide) (base (by decide) (by decide) (by decide)) l (by decide)
  have r : Pack 4 3 5 1 := step (y:=1) (x:=4) (e:=0) (by decide) (by decide)
    (by decide) (pad m (by decide) (by decide) (by decide) (by decide)) a (by decide)
  have z : Pack 3 3 2 0 := step (y:=1) (x:=1) (e:=0) (by decide) (by decide)
    (by decide) l (pad l (by decide) (by decide) (by decide) (by decide)) (by decide)
  have s : Pack 4 4 3 0 := step (y:=1) (x:=2) (e:=0) (by decide) (by decide)
    (by decide) m z (by decide)
  exact ⟨step (y:=3) (x:=5) (e:=1) (by decide) (by decide) (by decide) s r (by decide),
    by decide⟩

#print axioms uniform
#print axioms five
end Groups
