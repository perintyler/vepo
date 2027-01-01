import BranchRawLaw
namespace Envelope
namespace HistoryBranchHidden
open HistoryBranchBias HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

def Outside (U : Extension) (x : Nat) (s t : Fin n → Bool) :=
  ∀ q, q.val+2∉U.parents x → s q=t q

theorem shiftOld (e : Outside U x s t) (z : y∉U.parents x) (p : (graph s).row y c i) :
    (graph t).row y c i := by
  rcases paths p.2 with ⟨rfl,rfl⟩|⟨a,rfl⟩|⟨b,rfl,rfl⟩
  · exact ⟨p.1,.self _⟩
  · refine ⟨p.1,.step ?_ (.self _)⟩
    rcases a with ⟨l,h|⟨m,g|⟨r,q,d,w⟩⟩⟩
    · exact ⟨l,.inl h⟩
    · exact ⟨l,.inr ⟨m,.inl g⟩⟩
    subst y
    exact ⟨l,.inr ⟨m,.inr ⟨r,q,rfl,(e q z).symm.trans w⟩⟩⟩
  exact ⟨p.1,.step ⟨p.1,.inr ⟨b,.inl rfl⟩⟩
    (.step ⟨Nat.zero_le _,.inl ⟨rfl,rfl⟩⟩ (.self _))⟩

theorem reroute (u : Solo n U) (a : Advantage n U x) (e : Outside U x s t)
    (z : y∉U.parents x) (p : via U s y c i) : ∃ j, via U t y c j ∧ j≤i := by
  by_cases d : c=1
  · subst c
    by_cases f : U.fresh y
    · have yx := sole u f a.1
      subst y
      obtain ⟨_,_,_,_,b⟩ := starts u f (u.2.1 1 (by unfold visible;omega)) p
      exact ⟨1,(costs u a t).2.1,by omega⟩
    cases p with
    | old r => exact ⟨_,.old (shiftOld e z r),Nat.le_refl _⟩
    | self h | step h => contradiction
  exact ⟨_,samePath t d p,Nat.le_refl _⟩

#print axioms shiftOld
#print axioms reroute
end HistoryBranchHidden
end Envelope
