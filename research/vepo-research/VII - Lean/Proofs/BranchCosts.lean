import BranchAppend
namespace Envelope
namespace HistoryBranchOne
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

theorem hub (s : Fin n → Bool) (q : Fin n) :
    extRow s (q.val+2) 0 1 :=
  .old ⟨leaf q,.step ⟨leaf q,.inr ⟨by omega,.inl rfl⟩⟩ (.self _)⟩

theorem near (h : 0<n) (s : Fin n → Bool) : extRow s (n+2) 0 2 :=
  .step rfl (by simp [add] : 2∈(add n).parents (n+2)) (hub s ⟨0,h⟩)

theorem direct (s : Fin n → Bool) : extRow s (n+2) 1 1 :=
  .step rfl (by simp [add] : 1∈(add n).parents (n+2))
    (.old ⟨by unfold visible;omega,.self _⟩)

theorem cost (h : 0<n) (r : extRow s (n+2) c k) (d : c≤1) : 2≤k+c := by
  obtain ⟨x,j,p,y,rfl⟩ := fromFresh h r d
  by_cases e : j=0
  · have := (graph s).diagonal.zero _ _ (e ▸ y)
    omega
  omega

theorem oldCost (r : extRow s 0 c i) : c≤1 ∧ c≤i := by
  have u := original (Nat.zero_le _) r
  rcases paths u.2 with p|⟨e,_⟩|p
  · omega
  · unfold arc at e
    omega
  omega

theorem startCost (q : Fin n) (r : extRow s (q.val+2) c k) (d : c≤1) :
    1≤k ∧ (c=1 → price s q≤k) := by
  have u := original (leaf q) r
  constructor
  · by_cases e : k=0
    · have := (graph s).diagonal.zero _ _ (e ▸ u)
      omega
    omega
  rintro rfl
  have h := (score s q).2 _ _ (pairSum (j:=0) u ⟨by unfold visible;omega,.self _⟩)
  unfold Before at h
  omega

#print axioms hub
#print axioms near
#print axioms direct
#print axioms cost
#print axioms oldCost
#print axioms startCost
end HistoryBranchOne
end Envelope
