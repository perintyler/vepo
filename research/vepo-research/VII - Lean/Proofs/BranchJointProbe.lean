import BranchJointNeed
namespace Envelope
namespace HistoryBranchJoint
open HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def weighted (s : Pattern n) := List.finRange n ++ side s false

def probe (s : Pattern n) := scan (weighted s) 2

theorem selects (s : Pattern n) (i : Fin n) :
    extract n (probe s) i=true := by
  have t : n+3∈probe s := contains.mpr (.inr ⟨by decide,rfl⟩)
  have l : i.val+2∈probe s :=
    contains.mpr (.inl ⟨i,List.mem_append_left _ (List.mem_finRange _),rfl⟩)
  simp [extract,t,l]

theorem bound (a : Single s) : HistoryBranchRaw.test s (probe s) := by
  obtain ⟨i,h⟩ := a
  have p : i∈weighted s := List.mem_append_left _ (List.mem_finRange _)
  rw [probe,HistoryBranchTest.threshold (d:=2) s (List.ne_nil_of_mem p) (by decide)]
  have u : (side s false).filter s=[] := by
    simp [side,List.filter_filter]
  have d : ((List.finRange n).filter s) ⊆ [i] := by simp [List.subset_def,h]
  have v := List.Nodup.length_le_of_subset ((List.nodup_finRange _).filter _) d
  simp [weighted,u]
  simp at v
  omega

theorem only (s t : Pattern n) (a : HistoryBranchRaw.test t (probe s)) : Below t s := by
  intro i b
  by_cases z : s i=true
  · exact z
  have p : i∈weighted s := List.mem_append_left _ (List.mem_finRange _)
  rw [probe,HistoryBranchTest.threshold (d:=2) t (List.ne_nil_of_mem p) (by decide),weighted,List.filter_append,
    List.length_append] at a
  have u : i∈(List.finRange n).filter t := by simp [b]
  have v : i∈(side s false).filter t := by simp [side,b,Bool.eq_false_iff.mpr z]
  have := List.length_pos_of_mem u
  have := List.length_pos_of_mem v
  omega

theorem succeeds (a : Single s) : Cert answer s 1 := by
  have o : Over (HistoryBranchClass.allowed n) (probe s) := permitted _ _
  refine ⟨[probe s],by simpa [LegalList] using o,?_,by simp⟩
  intro t e
  have u := (pair _ _ o).mp (e _ (by simp))
  have l := only _ _ (u.1.mp (bound a))
  obtain ⟨i,h⟩ := a
  have d := dirty ((h i).mpr rfl) (selects s i)
  have v : t i=true := by
    apply Classical.byContradiction
    intro z
    have b : clean t (extract n (probe s))=true := by
      apply (zeros _ _).mpr
      intro j _
      exact Bool.eq_false_iff.mpr fun p => z ((h j |>.mp (l j p)) ▸ p)
    rw [← u.2,d] at b
    contradiction
  funext j
  exact Bool.eq_iff_iff.mpr ⟨l j,fun p => ((h j).mp p).symm ▸ v⟩

#print axioms selects
#print axioms bound
#print axioms only
#print axioms succeeds
end HistoryBranchJoint
end Envelope
