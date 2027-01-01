import BranchSolo
namespace Envelope
namespace HistoryBranchBias
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

theorem freshTarget (u : Solo n U) (r : via U s x c k) (d : U.fresh c) :
    x=c ∧ k=0 := by
  cases r with
  | old p => exact False.elim (((sep u s).2 _ _ _ p).2 d)
  | self => exact ⟨rfl,rfl⟩
  | step p e z =>
    exact False.elim (((sep u s).2 _ _ _ (oldPath u (parent u p e) z)).2 d)

theorem starts (u : Solo n U) (p : U.fresh x) (d : ¬U.fresh c) (r : via U s x c k) :
    ∃ y i, y∈U.parents x ∧ (graph s).row y c i ∧ k=i+1 := by
  cases r with
  | old v => exact False.elim (u.2.1 _ v.1 p)
  | self v => contradiction
  | step h e z => exact ⟨_,_,e,oldPath u (parent u h e) z,rfl⟩

theorem notRoot (h : (graph s).row x c k) (d : c≠1) : x≠1 := by
  rcases paths h.2 with o|⟨o,_⟩|o
  · omega
  · unfold arc at o
    omega
  omega

theorem hubPath (h : (graph s).row x c k) (d : c≠1) :
    ∃ i, (graph s).row x 0 i ∧ i≤1 := by
  have e := notRoot h d
  by_cases b : x=0
  · subst x; exact ⟨0,⟨h.1,.self _⟩,by decide⟩
  exact ⟨1,⟨h.1,.step ⟨h.1,.inr ⟨by omega,.inl rfl⟩⟩ (.self _)⟩,by decide⟩

#print axioms freshTarget
#print axioms starts
#print axioms notRoot
#print axioms hubPath
end HistoryBranchBias
end Envelope
