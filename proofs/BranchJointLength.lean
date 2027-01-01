import BranchJointShort
namespace Envelope
namespace HistoryBranchJoint
open HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {j : Fin n} {v : Word}

theorem permGap (p : w.Perm v) (a : Gap i v) : Gap i w := by
  have b : Active n w := by
    obtain ⟨t,r,k,h⟩ := a.2.1.1
    exact ⟨p.mem_iff.mpr t,fun e => r (p.mem_iff.mp e),k,p.mem_iff.mpr h⟩
  have u (k : Fin n) : HistoryBranchRaw.test (point k) w ↔ HistoryBranchRaw.test (point k) v := by
    rw [HistoryBranchRaw.test,HistoryBranchRaw.test,and_iff_right b,and_iff_right a.2.1.1,
      weight,weight,p.count_eq _,p.count_eq _,p.count_eq _,p.count_eq _]
  refine ⟨?_,(u i).mpr a.2.1,fun k d e => a.2.2 k d ((u k).mp e)⟩
  intro k
  simpa only [extract,decide_eq_true_eq,p.mem_iff] using a.1 k

theorem exactSize (d : j≠i) :
    (Over (HistoryBranchClass.allowed n) w ∧ Identifies answer (point i) [w] ∧ w.length≤2*n+1) ↔
    w.Perm (probe (point i)) := by
  constructor
  · rintro ⟨o,h,b⟩
    exact rigid d o h b
  intro p
  have o : Over (HistoryBranchClass.allowed n) (probe (point i)) := permitted _ _
  have z : Over (HistoryBranchClass.allowed n) w := fun x m => o x (p.mem_iff.mp m)
  exact ⟨z,enoughGap z (permGap p (neededGap d o (pointProbe i))),
    Nat.le_of_eq (p.length_eq.trans (lengthProbe i))⟩

#print axioms permGap
#print axioms exactSize
end HistoryBranchJoint
end Envelope
