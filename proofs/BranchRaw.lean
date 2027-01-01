import BranchAdvantage
namespace Envelope
namespace HistoryBranchBias
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

def query (q : Fin n) (x : Nat) : Word := [q.val+2,0,x,x]

theorem shift {V : Extension} (u : Solo n U) (a : Advantage n U x)
    (v : Solo n V) (b : Advantage n V y) (q : Fin n)
    (z : Envelope.Sum (via U s) (query q x) c k) :
    ∃ m, Envelope.Sum (via V s) (query q y) c m ∧ m≤k := by
  obtain ⟨i,_,p,⟨j,_,r,g,rfl⟩,rfl⟩ := z
  obtain ⟨l,o,h,e,rfl⟩ := HistoryPairCost.split g
  have t := oldPath u (Nat.zero_le _) r
  have d : c≤1 := by
    rcases paths t.2 with m|⟨m,_⟩|m
    · omega
    · have := HistoryBranches.two m;omega
    omega
  have f := (costs u a s).2.2 _ _ d h
  have f' := (costs u a s).2.2 _ _ d e
  have m : ∃ k, via V s y c k ∧ k≤l ∧ k≤o := by
    rcases (show c=0 ∨ c=1 by omega) with rfl|rfl
    · exact ⟨2,(costs v b s).1,by omega,by omega⟩
    exact ⟨1,(costs v b s).2.1,by omega,by omega⟩
  obtain ⟨j',w,d',e'⟩ := m
  exact ⟨_,⟨i,j+(j'+j'),.old (oldPath u (leaf q) p),⟨j,_,.old t,pairSum w w,rfl⟩,rfl⟩,
    by omega⟩

theorem reads (u : Solo n U) (a : Advantage n U x) (s : Fin n → Bool) (q : Fin n) :
    Picks (via U s) (query q x) 1 ↔ s q=true := by
  obtain ⟨v,b⟩ := canonical q
  have h := HistoryBranchOne.result s q
  obtain ⟨m,r,e⟩ := shift v b u a q h.1
  have z : Best (via U s) (query q x) (if s q then 1 else 0) m := by
    refine ⟨r,fun d k p => ?_⟩
    obtain ⟨l,t,f⟩ := shift u a v b q p
    have i := h.2 d l t
    unfold Before at *
    omega
  constructor
  · rintro ⟨_,_,p⟩
    have f := (Envelope.unique z p).1
    split at f
    · assumption
    contradiction
  intro b
  rw [ite_eq_left b] at z
  exact ⟨by simp [query],_,z⟩

#print axioms shift
#print axioms reads
end HistoryBranchBias
end Envelope
