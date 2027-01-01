import BranchJointBag
namespace Envelope
namespace HistoryBranchJoint
open HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {j : Fin n}

theorem includeProbe (g : Gap i w) : ∃ u, w.Perm (probe (point i)++u) := by
  apply splitBag
  intro x
  by_cases h : x∈probe (point i)
  · rcases contains.mp h with ⟨q,_,rfl⟩|⟨_,rfl⟩
    · rw [probeCounts]
      exact (counts g).2 q
    rw [probe,(HistoryBranchTest.count (point i) _ _).2]
    exact (counts g).1
  rw [List.count_eq_zero_of_not_mem h]
  exact Nat.zero_le _

theorem shortest (d : j≠i) (o : Over (HistoryBranchClass.allowed n) w)
    (h : Identifies answer (point i) [w]) : 2*n+1≤w.length := by
  obtain ⟨l,e⟩ := includeProbe (neededGap d o h)
  rw [e.length_eq,List.length_append,lengthProbe]
  omega

theorem rigid (d : j≠i) (o : Over (HistoryBranchClass.allowed n) w)
    (h : Identifies answer (point i) [w]) (b : w.length≤2*n+1) :
    w.Perm (probe (point i)) := by
  obtain ⟨l,e⟩ := includeProbe (neededGap d o h)
  rw [e.length_eq,List.length_append,lengthProbe] at b
  have z : l=[] := List.length_eq_zero_iff.mp (by omega)
  simpa [z] using e

theorem pointProbe (i : Fin n) : Identifies answer (point i) [probe (point i)] := by
  have a : Single (point i) := ⟨i,by simp [point]⟩
  have o : Over (HistoryBranchClass.allowed n) (probe (point i)) := permitted _ _
  apply enoughGap o
  refine ⟨selects _,bound a,?_⟩
  intro j d h
  have u := only _ _ h j (show point j j=true by simp [point])
  simp [point,d] at u

#print axioms includeProbe
#print axioms shortest
#print axioms rigid
#print axioms pointProbe
end HistoryBranchJoint
end Envelope
