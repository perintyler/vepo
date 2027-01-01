import BranchRepeat
namespace Envelope
namespace HistoryBranchOne
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

theorem visibleWord (q : Fin n) :
    Over (fun x => visible n x ∨ (add n).fresh x) (readWord q) := by
  have := q.isLt
  simp [readWord,Over,add,visible]
  omega

theorem reply (s : Fin n → Bool) (q : Fin n) :
    Picks (extRow s) (readWord q) 1 ↔ s q=true := by
  have r := result s q
  constructor
  · rintro ⟨_,_,b⟩
    have t := (Envelope.unique r b).1
    split at t
    · assumption
    contradiction
  intro h
  rw [ite_eq_left h] at r
  exact ⟨by simp [readWord],_,r⟩

theorem law (s t : Fin n → Bool) :
    (∀ q : Fin n, Picks (extRow s) (readWord q) 1 ↔ Picks (extRow t) (readWord q) 1) ↔
    Substitutable (visible n) (graph s).row (graph t).row := by
  rw [HistoryBranches.law,funext_iff]
  simp [reply]

theorem withoutRepeat (s : Fin n → Bool) (q : Fin n) :
    Best (extRow s) [q.val+2,0,n+2] 0 3 := by
  refine ⟨⟨1,2,hub s q,pairSum (i:=0) (.old ⟨Nat.zero_le _,.self _⟩)
    (near (Nat.zero_lt_of_lt q.isLt) s),rfl⟩,?_⟩
  intro c k r
  obtain ⟨i,_,z,⟨j,_,p,⟨u,_,v,_,rfl⟩,rfl⟩,rfl⟩ := r
  obtain ⟨e,f⟩ := oldCost p
  have a := (startCost q z e).1
  have d := cost (Nat.zero_lt_of_lt q.isLt) v e
  unfold Before
  omega

#print axioms visibleWord
#print axioms reply
#print axioms law
#print axioms withoutRepeat
end HistoryBranchOne
end Envelope
