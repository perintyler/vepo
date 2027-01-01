import BranchJointProbe
namespace Envelope
namespace HistoryBranchJoint
open HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

open Classical in
noncomputable def need (s : Pattern n) := if Single s then 1 else budget s

theorem attain (s : Pattern n) : Cert answer s (need s) := by
  unfold need
  split
  · next a => exact succeeds a
  exact reuse (solution s)

theorem lower {m : Nat} (a : Cert answer s m) : need s≤m := by
  obtain ⟨ws,l,k,b⟩ := a
  refine Nat.le_trans ?_ b
  match ws with
  | [] =>
    have z := zeroWidth k
    subst n
    simp [need,Single,budget,steps,side]
  | [w] =>
    rcases one (l w (by simp)) k with p|⟨d,rfl⟩
    · simp [need,p]
    unfold need
    split
    · exact Nat.le_refl _
    exact uniform n d
  | _::_::_ =>
    have h := stepsLe s true
    have p := stepsLe s false
    simp only [need,budget,List.length_cons]
    split <;> omega

theorem law (s : Pattern n) (m : Nat) :
    (Worst answer s m ↔ Accept answer s m) ∧ (Accept answer s m ↔ need s≤m) := by
  have p := general answer s m
  exact ⟨p.1,p.2.trans ⟨lower,fun h => relax (attain s) h⟩⟩

#print axioms attain
#print axioms lower
#print axioms law
end HistoryBranchJoint
end Envelope
