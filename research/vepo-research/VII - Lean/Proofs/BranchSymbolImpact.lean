import BranchSymbolSet
namespace Envelope
namespace HistoryBranchSymbols
open HistoryBranchJoint HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def Impact (s : Pattern n) (w : Word) (i : Fin n) :=
  answer s w≠answer (toggled s i) w

theorem seen (o : Over (HistoryBranchClass.allowed n) w) (h : Impact s w i) :
    extract n w i=true := by
  apply Classical.byContradiction
  intro p
  apply h
  apply (HistoryBranchJoint.pair _ _ o).mpr
  refine ⟨?_,(sameElsewhere (Bool.eq_false_iff.mpr p)).symm⟩
  by_cases a : Active n w
  · have e : cost s w=cost (toggled s i) w := by
      apply localCost
      intro j u
      have d : j≠i := by
        intro e
        subst j
        exact p (by simp [extract,a.1,u])
      simp [toggled,d]
    rw [strict _ a,strict _ a,e]
  simp [HistoryBranchRaw.test,a]

theorem expense (o : Over (HistoryBranchClass.allowed n) w) (h : Impact s w i) :
    (selected s w).length + (if s i then 0 else 1) ≤ w.count (n+3) := by
  have v := seen o h
  have u := List.count_pos_iff.mpr (of_decide_eq_true v).1
  by_cases p : clean (toggled s i) (extract n w)≠clean s (extract n w)
  · have r := required p
    have b : selected s w ⊆ (if s i then [i] else []) := by
      intro j m
      obtain ⟨a,d⟩ := membership.mp m
      obtain rfl := r.2 j d a
      simp [a]
    have l := (unique s w).length_le_of_subset b
    cases a : s i <;> simp only [a,Bool.false_eq_true,↓reduceIte,List.length_singleton,
      List.length_nil] at l ⊢ <;> omega
  have z : ¬(HistoryBranchRaw.test s w ↔ HistoryBranchRaw.test (toggled s i) w) :=
    fun b => h ((HistoryBranchJoint.pair _ _ o).mpr ⟨b,(Classical.not_not.mp p).symm⟩)
  by_cases b : HistoryBranchRaw.test s w
  · have l := minimumLoss s w
    have := b.2
    split <;> omega
  have a : HistoryBranchRaw.test (toggled s i) w :=
    Classical.byContradiction fun f => z (iff_of_false b f)
  have d : s i=true := by
    apply Classical.byContradiction
    intro f
    apply b
    refine antitone ?_ a
    intro j e
    have p : j≠i := fun h => f (h ▸ e)
    simp [toggled,p,e]
  have l := afterFlip s w i
  have := a.2
  simp [d]
  omega

#print axioms seen
#print axioms expense
end HistoryBranchSymbols
end Envelope
