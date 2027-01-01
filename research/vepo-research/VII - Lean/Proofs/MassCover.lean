import OrderedBags
import OptimalRegions
namespace Pins
namespace Trade
variable {V W : Type} {k : Nat}

theorem counted {P : V → Prop} {xs : List V} :
    0 < count P xs ↔ ∃ i, i ∈ xs ∧ P i := by
  classical
  simp [count,List.length_filter_pos_iff]

theorem bounded (P : V → Prop) (xs : List V) : count P xs ≤ xs.length :=
  List.length_filter_le _ _

theorem yes (P : V → Prop) (x : V) (xs : List V) (p : P x) :
    count P (x::xs) = 1 + count P xs := by
  simp [count,p,Nat.add_comm]

theorem no (P : V → Prop) (x : V) (xs : List V) (p : ¬ P x) :
    count P (x::xs) = count P xs := by simp [count,p]

theorem unite (P : V → Prop) (xs ys : List V) :
    count P (xs ++ ys) = count P xs + count P ys := by simp [count]

theorem pigeon (P : Nat → V → Prop) (xs : List V) (pos : 0 < xs.length)
    (h : ∀ x, x ∈ xs → ∃ i, i < k ∧ P i x) :
    ∃ j, j < k ∧ xs.length ≤ k * count (P j) xs := by
  classical
  have aux (l : List V) (c : ∀ x, x ∈ l → ∃ i, i < k ∧ P i x) :
      l.length ≤ ((List.range k).map fun i => count (P i) l).sum := by
    induction l with
    | nil => simp [count]
    | cons x l ih =>
      have prev := ih (fun y m => c y (by simp [m]))
      obtain ⟨j,t,a⟩ := c x (by simp)
      have eq (u : List Nat) : (u.map fun i => count (P i) (x::l)).sum =
          count (fun i => P i x) u + (u.map fun i => count (P i) l).sum := by
        induction u with
        | nil => rfl
        | cons i u step =>
          by_cases p : P i x
          · simp only [List.map_cons,List.sum_cons,step,yes _ _ _ p,yes (fun i => P i x) i u p]
            omega
          · simp only [List.map_cons,List.sum_cons,step,no _ _ _ p,no (fun i => P i x) i u p]
            omega
      have gain : 0 < count (fun i => P i x) (List.range k) :=
        counted.mpr ⟨j,List.mem_range.mpr t,a⟩
      rw [List.length_cons,eq]
      omega
  have start := aux xs h
  have ex : ∃ n, n ≤ xs.length ∧ ∃ i, i < k ∧ count (P i) xs = n := by
    cases xs with
    | nil => simp at pos
    | cons x xs =>
      obtain ⟨i,l,_⟩ := h x (by simp)
      exact ⟨_,bounded _ _,i,l,rfl⟩
  obtain ⟨n,⟨_,j,t,eq⟩,mx⟩ := Resident.greatestNat ex
  have upper (l : List Nat) (sub : ∀ i ∈ l, i < k) :
      (l.map fun i => count (P i) xs).sum ≤ l.length * n := by
    induction l with
    | nil => simp
    | cons i l ih =>
      have b := ih (fun j m => sub j (by simp [m]))
      have := mx _ (bounded (P i) xs) ⟨i,sub i (by simp),rfl⟩
      rw [List.map_cons,List.sum_cons,List.length_cons,Nat.succ_mul]
      omega
  have last := upper (List.range k) (fun i m => List.mem_range.mp m)
  rw [List.length_range] at last
  exact ⟨j,t,by rw [eq];exact Nat.le_trans start last⟩

#print axioms pigeon
end Trade
end Pins
