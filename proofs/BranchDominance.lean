import BranchTarget
namespace Envelope
namespace HistoryBranchBias
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

theorem hubCheap (u : Solo n U) (f : ¬Favors n U)
    (d : c≠1) (o : ¬U.fresh c) (h : via U s x c i) (r : via U t x 1 j) :
    ∃ k, via U s x 0 k ∧ k≤j := by
  by_cases p : U.fresh x
  · obtain ⟨y,_,e,v,_⟩ := starts u p o h
    obtain ⟨z,b,a,w,rfl⟩ := starts u p (u.2.1 1 (by unfold visible;omega)) r
    by_cases m : 0∈U.parents x
    · exact ⟨1,.step p m (.old ⟨Nat.zero_le _,.self _⟩),by omega⟩
    have y0 : y≠0 := fun d => m (d ▸ e)
    have y1 := notRoot v d
    have l := v.1
    unfold visible at l
    have b0 : b≠0 := by
      rintro rfl
      have b1 := (graph t).diagonal.zero _ _ w
      subst z
      exact f ⟨x,p,a,m,⟨y-2,by omega⟩,by simp;rw [show y-2+2=y by omega];exact e⟩
    obtain ⟨k,w,t⟩ := hubPath v d
    exact ⟨k+1,.step p e (.old w),by omega⟩
  have v : (graph s).row x c i := by
    cases h with
    | old a => exact a
    | self a | step a => contradiction
  have h1 := notRoot v d
  have w := oldPath u v.1 r
  have j0 : j≠0 := fun e => h1 ((graph t).diagonal.zero _ _ (e ▸ w))
  obtain ⟨k,b,z⟩ := hubPath v d
  exact ⟨k,.old b,by omega⟩

#print axioms hubCheap
end HistoryBranchBias
end Envelope
