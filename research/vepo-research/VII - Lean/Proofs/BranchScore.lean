import BranchWinners
namespace Envelope
namespace HistoryBranches
open HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

def price (s : Fin n → Bool) (q : Fin n) := if s q then 1 else 2

theorem leaf (q : Fin n) : visible n (q.val+2) := by
  unfold visible
  omega

theorem score (s : Fin n → Bool) (q : Fin n) :
    Best (graph s).row [q.val+2,1] 1 (price s q) := by
  have r : (graph s).row (q.val+2) 1 (price s q) := by
    refine ⟨leaf q,?_⟩
    unfold price
    split
    · next p => exact .step ⟨leaf q,.inr ⟨by omega,.inr ⟨rfl,q,rfl,p⟩⟩⟩ (.self _)
    exact .step ⟨leaf q,.inr ⟨by omega,.inl rfl⟩⟩
      (.step ⟨Nat.zero_le _,.inl ⟨rfl,rfl⟩⟩ (.self _))
  refine ⟨pairSum (j:=0) r ⟨by unfold visible;omega,.self _⟩,?_⟩
  intro d m p
  obtain ⟨i,j,u,v,rfl⟩ := HistoryPairCost.split p
  have h : d=1 := by
    rcases paths v.2 with z|⟨z,_⟩|z
    · omega
    · unfold arc at z
      omega
    omega
  subst d
  have l : price s q≤i := by
    rcases paths u.2 with z|⟨e,rfl⟩|z
    · omega
    · obtain ⟨_,⟨b,_⟩|⟨_,b|⟨_,y,t,h⟩⟩⟩ := e
      · omega
      · omega
      have a : q=y := Fin.ext (by omega)
      simp [price,a,h]
    unfold price
    split <;> omega
  unfold Before
  omega

#print axioms leaf
#print axioms score
end HistoryBranches
end Envelope
