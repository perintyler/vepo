import BranchJointAnswer
namespace Envelope
namespace HistoryBranchJoint
open HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def point (i : Fin n) : Pattern n := fun j => decide (j=i)

theorem dirty (p : s i=true) (b : g i=true) : clean s g=false := by
  apply Bool.eq_false_iff.mpr
  intro h
  have a := (zeros s g).mp h i b
  rw [p] at a
  contradiction

theorem one (o : Over (HistoryBranchClass.allowed n) w) (h : Identifies answer s [w]) :
    Single s ∨ ∃ b, s=sameBit n b := by
  by_cases z : ∃ i, s i=true
  · obtain ⟨i,p⟩ := z
    have f := allRead o h i
    have a := dirty p f
    by_cases e : HistoryBranchRaw.test s w
    · have l : Below (point i) s := by
        intro j b
        simp [point] at b
        exact b.symm ▸ p
      have u : answer s w=answer (point i) w := by
        rw [pair _ _ o,a,dirty (show point i i=true by simp [point]) f]
        exact ⟨⟨fun _ => antitone l e,fun _ => e⟩,rfl⟩
      have k := h (point i) (by simpa using u)
      exact .inl ⟨i,by rw [← k];simp [point]⟩
    have u : answer s w=answer (sameBit n true) w := by
      rw [pair _ _ o,a,dirty (show sameBit n true i=true from rfl) f]
      exact ⟨⟨fun v => False.elim (e v),antitone (by simp [Below,sameBit])⟩,rfl⟩
    exact .inr ⟨true,(h _ (by simpa using u)).symm⟩
  exact .inr ⟨false,funext fun j => Bool.eq_false_iff.mpr (fun p => z ⟨j,p⟩)⟩

#print axioms dirty
#print axioms one
end HistoryBranchJoint
end Envelope
