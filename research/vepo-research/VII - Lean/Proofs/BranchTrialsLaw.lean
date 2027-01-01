import BranchTrialsNeed
namespace Envelope
namespace HistoryBranchTrials
open HistoryBranchHidden HistoryBranchBias HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}
variable {us : List Extension} {m : Nat}

theorem law (n m d k : Nat) :
    Feasible n m d k ↔ n=0 ∨
      (1≤m ∧ 1≤d ∧ 2≤k ∧ (2≤d ∨ (2≤m ∧ 2≤n))) := by
  constructor
  · intro h
    by_cases p : n=0
    · exact .inl p
    exact .inr (need h (by omega))
  rintro (rfl|⟨l,p,q,a⟩)
  · exact ⟨[],Nat.zero_le _,by simp,fun _ _ _ => funext fun i => Fin.elim0 i⟩
  rcases a with e|⟨w,b⟩
  · obtain ⟨U,i,j,g,h,c⟩ := (HistoryBranchHidden.law n d k).mpr (.inr ⟨e,q⟩)
    refine ⟨[U],l,?_,fun s t z => c s t (z U (by simp))⟩
    intro V a
    rw [List.mem_singleton] at a
    subst V
    exact ⟨i,j,g,h⟩
  let i : Fin n := ⟨0,by omega⟩
  let j : Fin n := ⟨1,b⟩
  have ok (x : Fin n) : Permit n d k (arm x) := by
    obtain ⟨⟨u,r,⟨a,m,e⟩⟩,_,z⟩ := armOk x
    exact ⟨u,r,⟨a,Nat.le_trans m p,e⟩,fun y h => Nat.le_trans (z y h) q⟩
  refine ⟨[arm i,arm j],w,?_,pair (show i≠j from fun h => Nat.zero_ne_one (congrArg Fin.val h))⟩
  simp [ok]

#print axioms law
end HistoryBranchTrials
end Envelope
