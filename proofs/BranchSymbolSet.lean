import BranchJointLength
namespace Envelope
namespace HistoryBranchSymbols
open HistoryBranchJoint HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def selected (s : Pattern n) (w : Word) :=
  (List.finRange n).filter fun i => s i && extract n w i

theorem membership : i∈selected s w ↔ s i=true ∧ extract n w i=true := by
  simp [selected]

theorem unique (s : Pattern n) (w : Word) : (selected s w).Nodup :=
  (List.nodup_finRange _).filter _

theorem distinct (d : qs.Nodup) : (qs.map (fun j => j.val+2)).Nodup := by
  induction qs with
  | nil => exact .nil
  | cons i l ih =>
    obtain ⟨p,q⟩ := List.nodup_cons.mp d
    exact List.nodup_cons.mpr ⟨by
      simp
      exact fun j m e => p (Fin.ext e ▸ m),ih q⟩

theorem charges (s : Pattern n) (w : Word) :
    (w.filter (fun x => HistoryBranchRaw.penalty s x==1)).length ≤ losses s w := by
  induction w with
  | nil => simp [losses]
  | cons x w ih =>
    simp only [losses,List.filter_cons,List.map_cons,List.sum_cons,beq_iff_eq] at *
    split
    · rw [List.length_cons];omega
    omega

theorem minimumLoss (s : Pattern n) (w : Word) : (selected s w).length ≤ losses s w := by
  have h : (selected s w).map (fun j => j.val+2) ⊆
      w.filter (fun x => HistoryBranchRaw.penalty s x==1) := by
    intro x m
    obtain ⟨j,b,rfl⟩ := List.mem_map.mp m
    obtain ⟨a,c⟩ := membership.mp b
    have p := (of_decide_eq_true c).2
    simp [HistoryBranchRaw.penalty,p,a,show j.val≠n by omega,show j.val+2≤n+1 by omega]
  have l := (distinct (unique s w)).length_le_of_subset h
  rw [List.length_map] at l
  exact Nat.le_trans l (charges s w)

theorem afterFlip (s : Pattern n) (w : Word) (i : Fin n) :
    (selected s w).length ≤ losses (toggled s i) w + 1 := by
  have p : selected s w ⊆ i::selected (toggled s i) w := by
    intro j b
    obtain ⟨u,v⟩ := membership.mp b
    by_cases d : j=i
    · exact List.mem_cons.mpr (.inl d)
    exact List.mem_cons.mpr (.inr (membership.mpr ⟨by simp [toggled,d,u],v⟩))
  exact Nat.le_trans ((unique s w).length_le_of_subset p)
    (Nat.succ_le_succ (minimumLoss _ _))

#print axioms membership
#print axioms unique
#print axioms distinct
#print axioms charges
#print axioms minimumLoss
#print axioms afterFlip
end HistoryBranchSymbols
end Envelope
