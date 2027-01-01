import BranchBlindLaw
namespace Envelope
namespace HistoryBranchBias
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

def Advantage (n : Nat) (U : Extension) (x : Nat) :=
  U.fresh x ∧ 1∈U.parents x ∧ 0∉U.parents x ∧ ∃ q : Fin n, q.val+2∈U.parents x

theorem costs (u : Solo n U) (a : Advantage n U x) (s : Fin n → Bool) :
    via U s x 0 2 ∧ via U s x 1 1 ∧
      ∀ c k, c≤1 → via U s x c k → 2≤k+c := by
  obtain ⟨p,r,d,q,h⟩ := a
  refine ⟨.step p h (.old ⟨leaf q,.step ⟨leaf q,.inr ⟨by omega,.inl rfl⟩⟩ (.self _)⟩),
    .step p r (.old ⟨by unfold visible;omega,.self _⟩),?_⟩
  intro c k b z
  obtain ⟨y,i,e,v,rfl⟩ := starts u p (u.2.1 c (by unfold visible;omega)) z
  have y0 : y≠0 := fun g => d (g ▸ e)
  by_cases i0 : i=0
  · have := (graph s).diagonal.zero _ _ (i0 ▸ v)
    omega
  omega

theorem canonical (q : Fin n) :
    Solo n (HistoryBranchOne.add n) ∧ Advantage n (HistoryBranchOne.add n) (n+2) := by
  have h := Nat.zero_lt_of_lt q.isLt
  have b := HistoryBranchOne.safe h (fun _ => false)
  exact ⟨⟨b.1,b.2.1,HistoryBranchLimit.one _ (by decide)⟩,
    rfl,by simp [HistoryBranchOne.add],by simp [HistoryBranchOne.add],
    ⟨0,h⟩,by simp [HistoryBranchOne.add]⟩

#print axioms costs
#print axioms canonical
end HistoryBranchBias
end Envelope
