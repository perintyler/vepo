import BranchCosts
namespace Envelope
namespace HistoryBranchOne
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

def readWord (q : Fin n) : Word := [q.val+2,0,n+2,n+2]

theorem atHub (s : Fin n → Bool) (q : Fin n) : Envelope.Sum (extRow s) (readWord q) 0 5 :=
  ⟨1,4,hub s q,⟨0,4,.old ⟨Nat.zero_le _,.self _⟩,
    pairSum (near (Nat.zero_lt_of_lt q.isLt) s) (near (Nat.zero_lt_of_lt q.isLt) s),rfl⟩,rfl⟩

theorem atRoot (s : Fin n → Bool) (q : Fin n) :
    Envelope.Sum (extRow s) (readWord q) 1 (price s q+3) := by
  obtain ⟨i,j,u,v,e⟩ := HistoryPairCost.split (score s q).1
  have b := dag v.2
  have f : price s q=i := by omega
  rw [f]
  exact ⟨i,3,.old u,⟨1,2,.old ⟨Nat.zero_le _,.step ⟨Nat.zero_le _,.inl ⟨rfl,rfl⟩⟩ (.self _)⟩,
    pairSum (direct s) (direct s),rfl⟩,rfl⟩

theorem lower (q : Fin n) (z : Envelope.Sum (extRow s) (readWord q) c k) :
    (c=0 ∧ 5≤k) ∨ (c=1 ∧ price s q+3≤k) := by
  obtain ⟨i,_,l,⟨j,_,p,⟨u,_,b,⟨v,w,d,hw,rfl⟩,rfl⟩,rfl⟩,rfl⟩ := z
  change w=0 at hw
  obtain ⟨e,f⟩ := oldCost p
  have g := cost (Nat.zero_lt_of_lt q.isLt) b e
  have h := cost (Nat.zero_lt_of_lt q.isLt) d e
  have t := startCost q l e
  omega

theorem result (s : Fin n → Bool) (q : Fin n) :
    Best (extRow s) (readWord q) (if s q then 1 else 0) (if s q then 4 else 5) := by
  cases e : s q
  · refine ⟨atHub s q,fun d m z => ?_⟩
    have a := lower q z
    simp [price,e] at a
    simp [Before]
    omega
  refine ⟨by simpa [price,e] using atRoot s q,fun d m z => ?_⟩
  have a := lower q z
  simp [price,e] at a
  simp [Before]
  omega

#print axioms atHub
#print axioms atRoot
#print axioms lower
#print axioms result
end HistoryBranchOne
end Envelope
