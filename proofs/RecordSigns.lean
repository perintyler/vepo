import RecordUniversal
namespace CutModel
namespace Records

theorem test (fs : List File) (p : Pair) (a : p.1<p.2) :
    diff p (price fs) = if p∈keys fs then delta (group fs p) else 0 := by
  rw [← funext (grouped fs)]
  exact isolate p a _ _ (distinct _) (sorted fs)

theorem signed (fs : List File) (i j : Nat) (a : i<j) (b : Bool) :
    signs fs i j b ↔
      diff (i,j) (price fs)≠0 ∧ b=decide (0<diff (i,j) (price fs)) := by
  rw [test fs (i,j) a]
  by_cases h : (i,j)∈keys fs <;> simp [signs,h,Nat.ne_of_lt a]

theorem gain (fs : List File) (p : Pair) :
    diff p (total (compile fs))=2*diff p (price fs) := by
  simp only [diff,universal]
  omega

theorem unchanged (fs : List File) : signs (read (compile fs))=signs fs := by
  funext i j b
  apply propext
  by_cases a : i<j
  · rw [signed _ _ _ a,signed _ _ _ a,← total,gain]
    have g : 0<2*diff (i,j) (price fs) ↔ 0<diff (i,j) (price fs) := by omega
    simp [g]
  have none (gs : List File) : ¬ signs gs i j b := by
    rintro ⟨p,u,_⟩
    have t : i≤j := sorted gs (i,j) p
    omega
  exact iff_of_false (none _) (none _)

#print axioms unchanged
end Records
end CutModel
