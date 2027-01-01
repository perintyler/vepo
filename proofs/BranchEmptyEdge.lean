import BranchMaskedMenu
namespace Envelope
namespace HistoryBranchEdge
open HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

def zero (n : Nat) : Pattern n := sameBit n false

theorem bottom (p : Required s t) (z : ¬Above s t) :
    ∃ i : Fin n, (s=zero n ∧ t=point i) ∨ (s=point i ∧ t=zero n) := by
  rcases p with ⟨k,rfl⟩|a
  · have e (j : Fin n) (a : j≠k) : s j=false := by
      apply Bool.eq_false_iff.mpr
      intro b
      exact z (.inr ⟨j,b,by simp [toggled,a,b]⟩)
    refine ⟨k,?_⟩
    cases d : s k
    · left
      constructor <;> funext j <;> by_cases a : j=k <;>
        simp [toggled,a,point,zero,sameBit,d,e]
    right
    constructor <;> funext j <;> by_cases a : j=k <;>
      simp [toggled,a,point,zero,sameBit,d,e]
  exact False.elim (z (.inl a))

theorem parallel (o : Over (HistoryBranchClass.allowed n) w)
    (h : answer (zero n) w=answer (point i) w) (s : Pattern n) :
    answer s w=answer (toggled s i) w := by
  apply Classical.byContradiction
  intro r
  have b := HistoryBranchSymbols.seen o r
  have e := ((HistoryBranchJoint.pair _ _ o).mp h).2
  have d := HistoryBranchJoint.dirty (show point i i=true by simp [point]) b
  have c : clean (zero n) (extract n w)=true := (zeros _ _).mpr (fun _ _ => rfl)
  rw [e,d] at c
  contradiction

#print axioms bottom
#print axioms parallel
end HistoryBranchEdge
end Envelope
