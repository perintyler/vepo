import BranchRawBudget
namespace Envelope
namespace HistoryBranchTest
open HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {m : Nat}

theorem zeroWidth (a : Identifies f s []) : n=0 := by
  apply Classical.byContradiction
  intro b
  let q : Fin n := ⟨0,by omega⟩
  have h := congrFun (a (toggled s q) (by simp)) q
  simp [toggled] at h

theorem needed (a : Cert HistoryBranchRaw.raw s m) : budget s≤m := by
  obtain ⟨ws,l,k,b⟩ := a
  refine Nat.le_trans ?_ b
  match ws with
  | [] =>
    have z := zeroWidth k
    subst n
    simp [budget,steps,side]
  | [w] =>
    obtain ⟨d,e⟩ := extreme s (l w (by simp))
    have a := k (sameBit n d) (by simpa using e)
    rw [← a]
    exact uniform n d
  | _::_::_ =>
    have h := stepsLe s true
    have p := stepsLe s false
    simp only [budget,List.length_cons]
    omega

theorem relax {j : Nat} (a : Cert f s j) (p : j≤m) : Cert f s m := by
  obtain ⟨ws,l,k,b⟩ := a
  exact ⟨ws,l,k,Nat.le_trans b p⟩

theorem law (s : Pattern n) (m : Nat) :
    (Worst HistoryBranchRaw.raw s m ↔ Accept HistoryBranchRaw.raw s m) ∧
    (Accept HistoryBranchRaw.raw s m ↔ budget s≤m) := by
  have p := general HistoryBranchRaw.raw s m
  exact ⟨p.1,p.2.trans ⟨needed,fun h => relax (solution s) h⟩⟩

#print axioms zeroWidth
#print axioms needed
#print axioms relax
#print axioms law
end HistoryBranchTest
end Envelope
