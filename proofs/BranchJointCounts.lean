import BranchJointGap
namespace Envelope
namespace HistoryBranchJoint
open HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

theorem weight (i : Fin n) (w : Word) :
    losses (point i) w=w.count 0 + w.count (n+2) + w.count (i.val+2) := by
  induction w with
  | nil => simp [losses]
  | cons x l ih =>
    have e : HistoryBranchRaw.penalty (point i) x=
        (if x=0 then 1 else 0)+(if x=n+2 then 1 else 0)+(if x=i.val+2 then 1 else 0) := by
      simp only [HistoryBranchRaw.penalty,point,decide_eq_true_eq,Fin.ext_iff]
      grind
    simp only [losses,List.map_cons,List.sum_cons,List.count_cons,beq_iff_eq,e] at *
    omega

theorem counts (h : Gap i w) :
    2≤w.count (n+3) ∧ ∀ j : Fin n, (if j=i then 1 else 2) ≤ w.count (j.val+2) := by
  have p : i.val+2∈w := by simpa [extract,h.2.1.1.1] using h.1 i
  have a := List.count_pos_iff.mpr p
  have b := h.2.1.2
  rw [weight] at b
  refine ⟨by omega,?_⟩
  intro j
  split
  · next e => subst j; exact a
  next e =>
    have z : ¬losses (point j) w < w.count (n+3) :=
      fun q => h.2.2 j e ⟨h.2.1.1,q⟩
    rw [weight] at z
    omega

#print axioms weight
#print axioms counts
end HistoryBranchJoint
end Envelope
