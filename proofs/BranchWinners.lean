import BranchReach
namespace Envelope
namespace HistoryBranches
open HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

theorem stable (t : Fin n → Bool) (d : c≠1) (h : Best (graph s).row w c k) :
    Best (graph t).row w c k := by
  have m := move t d h.1
  refine ⟨m,fun y j p => ?_⟩
  by_cases e : y=1
  · subst y
    obtain ⟨u,z,l⟩ := bypass s d m p
    have b := h.2 0 u z
    unfold Before at *
    omega
  exact h.2 _ _ (move s e p)

theorem reachable (t : Fin n → Bool) (h : Envelope.Sum (graph s).row w c k) :
    ∃ i, Envelope.Sum (graph t).row w c i := by
  induction w generalizing k with
  | nil => exact ⟨0,rfl⟩
  | cons x w ih =>
    obtain ⟨i,j,p,q,rfl⟩ := h
    obtain ⟨a,z⟩ := (reaches s t x c).mp ⟨i,p⟩
    obtain ⟨b,u⟩ := ih q
    exact ⟨a+b,a,b,z,u,rfl⟩

theorem keep (t : Fin n → Bool) (h : Picks (graph s).row w c) :
    Picks (graph t).row w c := by
  obtain ⟨p,k,b⟩ := h
  refine ⟨p,?_⟩
  by_cases d : c=1
  · subst c
    obtain ⟨_,z⟩ := reachable t b.1
    obtain ⟨y,j,m⟩ := attain z
    by_cases e : y=1
    · subst y; exact ⟨j,m⟩
    exact False.elim (e (Envelope.unique (stable s e m) b).1)
  exact ⟨k,stable t d b⟩

theorem old (s t : Fin n → Bool) (w : Word) (c : Nat) :
    Picks (graph s).row w c ↔ Picks (graph t).row w c :=
  ⟨keep t,keep s⟩

#print axioms stable
#print axioms reachable
#print axioms keep
#print axioms old
end HistoryBranches
end Envelope
