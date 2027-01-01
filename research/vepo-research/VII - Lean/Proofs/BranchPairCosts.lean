import BranchPairExt
namespace Envelope
namespace HistoryBranchPair
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

theorem ends (h : row2 s (n+3) c k) (p : visible n c) :
    (c=0 ∧ 2≤k) ∨ (c=1 ∧ 1≤k) := by
  unfold visible at p
  cases h with
  | old a => have := a.1; unfold visible at this; omega
  | self => omega
  | @step _ y _ i _ e z =>
    simp [attach] at e
    rcases e with rfl|rfl
    · cases z with
      | old a => have := a.1; unfold visible at this; omega
      | self => omega
      | @step _ x _ b _ a v =>
        simp [attach] at a
        subst x
        have d := fromOld (Nat.zero_le _) v
        rcases paths d.2 with l|⟨l,_⟩|l
        · omega
        · have := HistoryBranches.two l
          omega
        omega
    have z' := fromOld (by unfold visible;omega) z
    rcases paths z'.2 with l|⟨l,_⟩|l
    · omega
    · unfold arc at l;omega
    omega

def pairWord (q : Fin n) : Word := [q.val+2,n+3]

theorem reduced (s : Fin n → Bool) (q : Fin n) :
    maxima (row2 s) (pairWord q)=pairWord q := by
  have r : ¬Reach (row2 s) (q.val+2) (n+3) := by
    rintro ⟨_,h⟩
    have := (graph s).bound.2 _ _ _ (fromOld (leaf q) h)
    omega
  have u : ¬Reach (row2 s) (n+3) (q.val+2) := by
    rintro ⟨_,h⟩
    have := ends h (leaf q)
    omega
  have d : q.val+2≠n+3 := by omega
  have l : (pairWord q).eraseDups=pairWord q := by
    simp [pairWord,List.eraseDups,List.eraseDupsBy,List.eraseDupsBy.loop,show (n+1==q.val)=false by simp;omega]
  unfold maxima
  rw [l]
  simp [pairWord,r,u,Ne.symm d]

#print axioms ends
#print axioms reduced
end HistoryBranchPair
end Envelope
