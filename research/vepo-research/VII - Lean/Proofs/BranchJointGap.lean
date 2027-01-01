import BranchJointLaw
namespace Envelope
namespace HistoryBranchJoint
open HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {j : Fin n}

theorem mayAdd (d : j≠i) (o : Over (HistoryBranchClass.allowed n) w)
    (h : Identifies answer (point i) [w]) : HistoryBranchRaw.test (point i) w := by
  apply Classical.byContradiction
  intro z
  have b := allRead o h i
  have p : answer (point i) w=answer (sameBit n true) w := by
    rw [pair _ _ o,dirty (show point i i=true by simp [point]) b,
      dirty (show sameBit n true i=true from rfl) b]
    exact ⟨⟨fun a => False.elim (z a),antitone (by simp [Below,sameBit])⟩,rfl⟩
  have := congrFun (h _ (by simpa using p)) j
  simp [point,sameBit,d] at this

def Gap (i : Fin n) (w : Word) :=
  (∀ j, extract n w j=true) ∧ HistoryBranchRaw.test (point i) w ∧
    ∀ j : Fin n, j≠i → ¬HistoryBranchRaw.test (point j) w

theorem neededGap (d : j≠i) (o : Over (HistoryBranchClass.allowed n) w)
    (h : Identifies answer (point i) [w]) : Gap i w := by
  have p := mayAdd d o h
  refine ⟨allRead o h,p,?_⟩
  intro x e a
  have r : answer (point i) w=answer (point x) w := by
    rw [pair _ _ o,dirty (show point i i=true by simp [point]) (allRead o h i),
      dirty (show point x x=true by simp [point]) (allRead o h x)]
    exact ⟨⟨fun _ => a,fun _ => p⟩,rfl⟩
  have := congrFun (h _ (by simpa using r)) x
  simp [point,e] at this

theorem enoughGap (o : Over (HistoryBranchClass.allowed n) w) (h : Gap i w) :
    Identifies answer (point i) [w] := by
  intro t e
  obtain ⟨a,b⟩ := (pair _ _ o).mp (e w (by simp))
  have u := a.mp h.2.1
  have k (j : Fin n) (p : t j=true) : j=i := by
    apply Classical.byContradiction
    intro d
    apply h.2.2 j d
    exact antitone (by simp [Below,point,p]) u
  have r : ∃ j, t j=true := by
    apply Classical.byContradiction
    intro z
    have c := (zeros t (extract n w)).mpr (fun j _ => Bool.eq_false_iff.mpr fun y => z ⟨j,y⟩)
    rw [← b,dirty (show point i i=true by simp [point]) (h.1 i)] at c
    contradiction
  obtain ⟨j,p⟩ := r
  obtain rfl := k j p
  funext v
  apply Bool.eq_iff_iff.mpr
  simp only [point,decide_eq_true_eq]
  exact ⟨k v,by rintro rfl;exact p⟩

#print axioms mayAdd
#print axioms neededGap
#print axioms enoughGap
end HistoryBranchJoint
end Envelope
