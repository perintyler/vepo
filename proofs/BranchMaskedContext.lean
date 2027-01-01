import BranchMaskedAnchor
namespace Envelope
namespace HistoryBranchMask
open HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

def Above (s t : Pattern n) := Swap s t ∨ ∃ k, s k=true ∧ t k=true

theorem partner (a : Swap s t) (b : s i≠t i) :
    ∃ j, s i≠s j ∧ t i≠t j := by
  obtain ⟨⟨x,c,d⟩,⟨y,e,f⟩⟩ := a
  cases z : s i
  · exact ⟨x,by simp [c],by simp_all⟩
  exact ⟨y,by simp [e],by simp_all⟩

theorem aligned (p : Trapped s t u v) (d : u i≠v i)
    (a : Above s t) (b : s j=t j) : s j=u j := by
  rcases a with h|⟨k,r,w⟩
  · obtain ⟨k,r,w⟩ := partner h (fun e => d (identical p e))
    exact context p (crossed p d r w) b
  exact context p (shared p d r w) b

theorem other (p : Trapped s t u v) (d : u i≠v i)
    (a : s i≠s j) (b : t i≠t j) : u j≠v j := by
  obtain ⟨q,r⟩ := balance p d a b
  rw [total] at q r
  intro e
  have := eqBit.mpr e
  exact d (eqBit.mp (by omega))

theorem changed (p : Trapped s t u v) (d : u i≠v i)
    (a : Required s t) (z : s j≠t j) : u j≠v j := by
  have h : s i≠t i := fun e => d (identical p e)
  rcases a with ⟨k,rfl⟩|b
  · have e : i=k := by
      apply Classical.byContradiction
      intro m
      exact h (by simp [toggled,m])
    have f : j=k := by
      apply Classical.byContradiction
      intro m
      exact z (by simp [toggled,m])
    rw [← e] at f
    exact f.symm ▸ d
  by_cases e : s i=s j
  · obtain ⟨k,x,y⟩ := partner b h
    have r := other p d x y
    have g : t i=t j := by cases m : s j <;> simp_all
    exact other p r (by rw [← e];exact Ne.symm x) (by rw [← g];exact Ne.symm y)
  exact other p d e (by cases m : s j <;> simp_all)

#print axioms partner
#print axioms aligned
#print axioms other
#print axioms changed
end HistoryBranchMask
end Envelope
