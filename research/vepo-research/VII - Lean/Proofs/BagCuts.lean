import BagChoice
namespace Resident

variable {n k : Nat}
def Cuts (n k : Nat) (c : Nat → Nat) :=
  c 0 = 0 ∧ c k = n ∧ ∀ i j, i ≤ j → j ≤ k → c i ≤ c j

def Index (k : Nat) (t : Fin n → Nat) :=
  (∀ q, t q < k) ∧ ∀ p q, p ≤ q → t p ≤ t q

def Match (t : Fin n → Nat) (c : Nat → Nat) (k : Nat) :=
  ∀ i, i ≤ k → ∀ q, q.val < c i ↔ t q < i

variable {t : Fin n → Nat} {c : Nat → Nat}

theorem fromIndex (h : Index k t) : ∃ c, Cuts n k c ∧ Match t c k := by
  let P := fun i j => ∀ q : Fin n, q.val < j → t q < i
  have ex (i : Nat) := greatestNat (P:=P i) (n:=n) ⟨0,Nat.zero_le _,fun _ lt => by omega⟩
  let c i := Classical.choose (ex i)
  have spec (i : Nat) : (c i ≤ n ∧ P i (c i)) ∧ ∀ j, j ≤ n → P i j → j ≤ c i :=
    Classical.choose_spec (ex i)
  have mat : Match t c k := by
    intro i _ q
    refine ⟨(spec i).1.2 q,fun l => ?_⟩
    have := (spec i).2 (q.val+1) (by omega) (by
      intro p a
      exact Nat.lt_of_le_of_lt (h.2 p q (by omega)) l)
    omega
  refine ⟨c,⟨?_,?_,?_⟩,mat⟩
  · have b := (spec 0).1.1
    by_cases l : 0 < c 0
    · have := (spec 0).1.2 ⟨0,by omega⟩ l
      omega
    omega
  · exact Nat.le_antisymm (spec k).1.1 ((spec k).2 n (Nat.le_refl _) (fun q _ => h.1 q))
  · intro i j le _
    exact (spec j).2 _ (spec i).1.1
      (fun q b => Nat.lt_of_lt_of_le ((spec i).1.2 q b) le)

theorem fromCuts (h : Cuts n k c) : ∃ t : Fin n → Nat, Index k t ∧ Match t c k := by
  have ex (q : Fin n) := leastNat (P:=fun i => q.val < c i) (n:=k) (by rw [h.2.1]; omega)
  let t q := Classical.choose (ex q) - 1
  have pos (q : Fin n) : 0 < Classical.choose (ex q) := by
    have a := (Classical.choose_spec (ex q)).1
    cases e : Classical.choose (ex q) with
    | zero => rw [e,h.1] at a; omega
    | succ => omega
  have mat : Match t c k := by
    intro i ik q
    have a := pos q
    unfold t
    constructor
    · intro l
      have := (Classical.choose_spec (ex q)).2 i l
      omega
    · intro l
      exact Nat.lt_of_lt_of_le (Classical.choose_spec (ex q)).1 (h.2.2 _ _ (by omega) ik)
  have b (q : Fin n) := (mat k (Nat.le_refl _) q).mp (by rw [h.2.1]; omega)
  refine ⟨t,⟨b,?_⟩,mat⟩
  intro p q pq
  have a := (mat (t q+1) (b q) q).mpr (by omega)
  have := (mat (t q+1) (b q) p).mp (by omega)
  omega

#print axioms fromIndex
#print axioms fromCuts
end Resident
