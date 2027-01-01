import BranchMaskedContext
namespace Envelope
namespace HistoryBranchMask
open HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

theorem pins (p : Trapped s t u v) (d : u i≠v i) (a : Required s t) (b : Above s t) :
    Pinned s t u := by
  intro j k e
  have r := paired p e
  simp only [total] at e r ⊢
  by_cases z : s j=t j
  · have m := eqBit.mpr z
    have q := eqBit.mpr (aligned p d b z)
    have l := eqBit.mpr (aligned (j:=k) p d b (eqBit.mp (by omega)))
    omega
  have x := changed p d a z
  have m : bit s j≠bit t j := fun e => z (eqBit.mp e)
  have q : bit u j≠bit v j := fun e => x (eqBit.mp e)
  have := bitLe s j
  have := bitLe s k
  have := bitLe t j
  have := bitLe t k
  have := bitLe u j
  have := bitLe u k
  have := bitLe v j
  have := bitLe v k
  omega

theorem forced (p : Trapped s t u v) (d : u≠v) (a : Required s t) (b : Above s t) :
    (u=s ∧ v=t) ∨ (u=t ∧ v=s) := by
  have m : ∃ i, u i≠v i := by
    apply Classical.byContradiction
    intro z
    exact d (funext fun i => Classical.byContradiction fun e => z ⟨i,e⟩)
  obtain ⟨i,r⟩ := m
  have h (x : Pattern n) (y : Pinned s t x) : x=s ∨ x=t := by
    rcases a with ⟨k,rfl⟩|g
    · exact pinnedFlip y
    exact pinnedSwap y g
  have x := h u (pins p r a b)
  have y := h v (pins (reverse p) (Ne.symm r) a b)
  grind

#print axioms pins
#print axioms forced
end HistoryBranchMask
end Envelope
