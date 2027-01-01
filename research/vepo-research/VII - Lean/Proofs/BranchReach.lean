import BranchRoutes
namespace Envelope
namespace HistoryBranches
open HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

theorem fixed (t : Fin n → Bool) (d : c≠1) (h : (graph s).row x c k) :
    (graph t).row x c k := by
  refine ⟨h.1,?_⟩
  rcases paths h.2 with ⟨rfl,rfl⟩|⟨e,rfl⟩|h
  · exact .self _
  · obtain ⟨p,⟨_,rfl⟩|⟨q,rfl|⟨rfl,_⟩⟩⟩ := e
    · contradiction
    · exact .step ⟨p,.inr ⟨q,.inl rfl⟩⟩ (.self _)
    contradiction
  exact False.elim (d h.2.1)

theorem reaches (s t : Fin n → Bool) (x c : Nat) :
    (∃ k, (graph s).row x c k) ↔ (∃ k, (graph t).row x c k) := by
  by_cases d : c=1
  · subst c
    exact ⟨fun ⟨_,p⟩ => connected t p.1,fun ⟨_,p⟩ => connected s p.1⟩
  exact ⟨fun ⟨k,p⟩ => ⟨k,fixed t d p⟩,fun ⟨k,p⟩ => ⟨k,fixed s d p⟩⟩

theorem move (t : Fin n → Bool) (d : c≠1) (h : Envelope.Sum (graph s).row w c k) :
    Envelope.Sum (graph t).row w c k := by
  induction w generalizing k with
  | nil => exact h
  | cons x w ih =>
    obtain ⟨i,j,p,q,rfl⟩ := h
    exact ⟨i,j,fixed t d p,ih q,rfl⟩

theorem bypass (t : Fin n → Bool) (d : c≠1)
    (h : Envelope.Sum (graph s).row w c i) (r : Envelope.Sum (graph s).row w 1 j) :
    ∃ k, Envelope.Sum (graph t).row w 0 k ∧ k≤j := by
  induction w generalizing i j with
  | nil => exact ⟨0,rfl,Nat.zero_le _⟩
  | cons x w ih =>
    obtain ⟨a,b,p,q,rfl⟩ := h
    obtain ⟨u,v,z,f,rfl⟩ := r
    obtain ⟨k,m,l⟩ := ih q f
    have e : x≠1 := by
      rcases paths p.2 with o|⟨o,_⟩|o
      · omega
      · unfold arc at o
        omega
      omega
    by_cases y : x=0
    · subst x
      exact ⟨0+k,⟨0,k,⟨p.1,.self _⟩,m,rfl⟩,by omega⟩
    have a : u≠0 := fun b => e ((graph s).diagonal.zero _ _ (b ▸ z))
    exact ⟨1+k,⟨1,k,⟨p.1,.step ⟨p.1,.inr ⟨by omega,.inl rfl⟩⟩ (.self _)⟩,m,rfl⟩,by omega⟩

#print axioms fixed
#print axioms reaches
#print axioms move
#print axioms bypass
end HistoryBranches
end Envelope
