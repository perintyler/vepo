import BranchJointCounts
namespace Envelope
namespace HistoryBranchJoint
open HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

theorem splitBag {v : Word} (h : ∀ x, v.count x≤w.count x) :
    ∃ u, w.Perm (v++u) := by
  induction v generalizing w with
  | nil => exact ⟨w,List.Perm.refl _⟩
  | cons x l ih =>
    have p := h x
    rw [List.count_cons_self] at p
    have m := List.count_pos_iff.mp (Nat.lt_of_lt_of_le (Nat.succ_pos _) p)
    have e (y : Nat) : l.count y≤(w.erase x).count y := by
      have a := h y
      rw [List.count_cons] at a
      rw [List.count_erase]
      omega
    obtain ⟨u,q⟩ := ih e
    exact ⟨u,(List.perm_cons_erase m).trans (q.cons _)⟩

theorem sideSize (i : Fin n) : (side (point i) false).length+1=n := by
  have p : (i :: side (point i) false).Perm (List.finRange n) := by
    apply (List.perm_ext_iff_of_nodup _ (List.nodup_finRange _)).mpr
    · simp [side,point]
      grind
    exact List.nodup_cons.mpr ⟨by simp [side,point],(List.nodup_finRange _).filter _⟩
  simpa using p.length_eq

theorem lengthProbe (i : Fin n) : (probe (point i)).length=2*n+1 := by
  have a := sideSize i
  simp [probe,scan,weighted]
  omega

theorem leafCount (l : List (Fin n)) (j : Fin n) :
    (l.map (fun a => a.val+2)).count (j.val+2)=l.count j := by
  induction l with
  | nil => rfl
  | cons a l ih => simp [List.count_cons,ih,Fin.ext_iff]

theorem probeCounts (i j : Fin n) :
    (probe (point i)).count (j.val+2)=(if j=i then 1 else 2) := by
  rw [probe,scan,List.count_append,leafCount,weighted,List.count_append,
    (List.nodup_finRange _).count,(show (side (point i) false).Nodup from
      (List.nodup_finRange _).filter _).count,List.count_replicate]
  simp [side,point]
  split <;> simp_all <;> omega

#print axioms splitBag
#print axioms sideSize
#print axioms lengthProbe
#print axioms leafCount
#print axioms probeCounts
end HistoryBranchJoint
end Envelope
