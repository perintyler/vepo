import ShortSolve
namespace Counts
namespace Short
variable {α : Type} {x : α} {xs : List α} {ys : List Nat} {ps : System α}
  {p q : Rule α} {y d k : Nat}

def Small (xs : List α) (k : Nat) (p : Rule α) :=
  p.demand ≤ k ∧ ∀ x ∈ xs, (p.coeff x).natAbs ≤ k

def Fits (xs : List α) (k : Nat) (ps : System α) := ∀ p ∈ ps, Small xs k p

theorem boundCancel (a : Small (x::xs) k p) (b : Small (x::xs) k q) :
    Small xs (2*k*k) (cancel x p q) := by
  have i := a.2 x (by simp)
  have j := b.2 x (by simp)
  have u : (-q.coeff x).toNat ≤ k := by omega
  have v : (p.coeff x).toNat ≤ k := by omega
  constructor
  · have := Nat.add_le_add (Nat.mul_le_mul u a.1) (Nat.mul_le_mul v b.1)
    simp only [cancel,blend]
    rw [Nat.mul_assoc,Nat.two_mul]
    exact this
  intro z m
  apply Nat.le_trans (Int.natAbs_add_le ..)
  simp only [Int.natAbs_mul,Int.natAbs_natCast]
  rw [Nat.mul_assoc,Nat.two_mul]
  exact Nat.add_le_add (Nat.mul_le_mul u (a.2 z (by simp [m])))
    (Nat.mul_le_mul v (b.2 z (by simp [m])))

theorem projectedSize (f : Fits (x::xs) k ps) (l : 1 ≤ k) :
    Fits xs (2*k*k) (project x ps) := by
  intro r m
  rcases List.mem_append.mp m with t|t
  · have a := f r (List.mem_filter.mp t).1
    have le : k ≤ 2*k*k := Nat.le_trans (by omega : k ≤ 2*k)
      (Nat.le_mul_of_pos_right (2*k) l)
    exact ⟨Nat.le_trans a.1 le,fun z h => Nat.le_trans (a.2 z (List.mem_cons_of_mem _ h)) le⟩
  obtain ⟨p,rp,z⟩ := List.mem_flatMap.mp t
  obtain ⟨q,rq,rfl⟩ := List.mem_map.mp z
  exact boundCancel (f p (List.mem_filter.mp rp).1) (f q (List.mem_filter.mp rq).1)

theorem price (f : Small xs k p) : (dot p.coeff xs ys).natAbs ≤ k*ys.sum := by
  induction xs generalizing ys with
  | nil => simp [dot]
  | cons x xs ih =>
    cases ys with
    | nil => simp [dot]
    | cons y ys =>
      rw [dot,List.sum_cons,Nat.mul_add]
      apply Nat.le_trans (Int.natAbs_add_le ..)
      rw [Int.natAbs_mul,Int.natAbs_natCast]
      exact Nat.add_le_add (Nat.mul_le_mul_right _ (f.2 x (by simp)))
        (ih ⟨f.1,fun _ m => f.2 _ (List.mem_cons_of_mem _ m)⟩)

#print axioms projectedSize
end Short
end Counts
