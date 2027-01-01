import ScalarScores
namespace Envelope
namespace Scalar
open Copies Cells SignedFace Pricing
variable {m a i j k n x : Nat} {w : Word}

def full (m k : Nat) : Word := List.replicate k 0 ++ PrivateQuery.labels (m+1)

theorem member (p : 0 < k) : x ∈ full m k ↔ domain m x := by
  simp [full,List.mem_replicate,PrivateQuery.listed,domain]
  omega

theorem arity (m k) : (full m k).length = k + (m+1) := by
  simp [full,PrivateQuery.labels]

theorem metrics (m k) : zeros (full m k) = k ∧ rest (full m k) = m+1 := by
  have z : 0 ∉ PrivateQuery.labels (m+1) := by simp [PrivateQuery.listed]
  have f : (PrivateQuery.labels (m+1)).filter (· != 0) = PrivateQuery.labels (m+1) := by
    apply List.filter_eq_self.mpr
    intro i t
    simp [Nat.ne_of_gt (PrivateQuery.listed.mp t).1]
  simp [full,zeros,rest,List.count_eq_zero_of_not_mem z,f]
  simp [PrivateQuery.labels]

theorem onlyGlobal (t : Sum (data m a) (full m k) i n) : i=A m ∨ i=B m := by
  have z := ((sum.mp t).1 (m+1) (List.mem_append_right _
    (PrivateQuery.listed.mpr (by omega)))).2
  unfold privateID at z
  omega

theorem fullA (m a) : Best (data m a) (full m (m+2)) (A m) (2*(m+1)) := by
  have o : Over (domain m) (full m (m+2)) := fun _ h => (member (by omega)).mp h
  obtain ⟨z,r⟩ := metrics m (m+2)
  constructor
  · simpa [amount,A,B,r,show ¬m+1≤m by omega,show m+1≠m+2 by omega] using cover m a _ _ o (.inl rfl)
  intro j n t
  have h := onlyGlobal t
  have := (sum.mp t).2
  unfold Before amount A B at *
  grind

theorem fullB (m a) (l : 0<m) : Best (data m a) (full m 1) (B m) 2 := by
  have o : Over (domain m) (full m 1) := fun _ h => (member (by decide)).mp h
  obtain ⟨z,r⟩ := metrics m 1
  constructor
  · simpa [amount,z] using cover m a _ _ o (.inr rfl)
  intro j n t
  have h := onlyGlobal t
  have := (sum.mp t).2
  unfold Before amount A B at *
  grind

theorem allInputs (p : 0 < k) (b : Best (data m a) (full m k) i n) :
    UsesAll (domain m) (data m a) i (full m k) :=
  ⟨fun _ h => (member p).mp h,⟨by rw [arity];omega,n,b⟩,
    fun _ z => (member p).mpr (Cells.visible z)⟩

#print axioms fullA
#print axioms fullB
end Scalar
end Envelope
