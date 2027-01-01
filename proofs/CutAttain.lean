import CutSelect
namespace CutModel
namespace Selector
variable {k j : Nat} {z : Bits}

theorem nonnegative (k : Nat) (x : Bits) (is : List Nat)
    (h : ∀ i∈is, 0≤price (block k i) x) : 0≤price (is.flatMap (block k)) x := by
  induction is with
  | nil => exact Int.le_refl _
  | cons i is ih =>
    rw [List.flatMap_cons,add]
    exact Int.add_nonneg (h _ (by simp)) (ih (fun _ p => h _ (by simp [p])))

theorem bottom (k : Nat) (x : Bits) (is : List Nat)
    (h : ∀ i∈is, i<2^k) (n : is.Nodup) : -1≤price (is.flatMap (block k)) x := by
  induction is with
  | nil => exact (by decide : (-1 : Int)≤0)
  | cons i is ih =>
    rw [List.flatMap_cons,add]
    obtain ⟨t,p⟩ := List.nodup_cons.mp n
    have l (j) (m : j∈is) := h j (by simp [m])
    by_cases e : Match k i x
    · have a : 0≤price (is.flatMap (block k)) x := by
        apply nonnegative
        intro j m
        apply inactive
        intro z
        exact t ((unique (l _ m) (h _ (by simp)) z e) ▸ m)
      have := (floor k i x).1
      omega
    have := inactive e
    specialize ih l p
    omega

theorem attain (p : j<2^k) (g : Good (z (u k j)) (z (v k j))) :
    price (files k) (lift k j z)= -1 ∧ Best (price (files k)) (lift k j z) := by
  have aux (is : List Nat) (n : is.Nodup) :
      price (is.flatMap (block k)) (lift k j z) = if j∈is then -1 else 0 := by
    induction is with
    | nil => simp [price]
    | cons i is ih =>
      obtain ⟨a,b⟩ := List.nodup_cons.mp n
      rw [List.flatMap_cons,add,ih b]
      by_cases e : i=j
      · subst i
        simp [on p g,a]
      simp [off e k z,Ne.symm e]
  have t : price (files k) (lift k j z)= -1 := by
    simpa [files,p] using aux (List.range (2^k)) List.nodup_range
  refine ⟨t,?_⟩
  intro x
  rw [t]
  exact bottom k x _ (fun _ a => List.mem_range.mp a) List.nodup_range

theorem negative (k : Nat) {x : Bits} (h : Best (price (files k)) x) :
    ∃ i, i<2^k ∧ Good (x (u k i)) (x (v k i)) := by
  have t := (attain (z:=fun _ => false) (Nat.two_pow_pos k) (by simp [Good])).1
  have m := h (lift k 0 (fun _ => false))
  rw [t] at m
  apply Classical.byContradiction
  intro c
  have a : 0≤price (files k) x := by
    apply nonnegative
    intro i u
    exact Int.le_of_not_gt (fun l => c ⟨i,List.mem_range.mp u,((floor ..).2 l).2⟩)
  omega

#print axioms negative
end Selector
end CutModel
