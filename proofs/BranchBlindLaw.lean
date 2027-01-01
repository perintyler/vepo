import BranchBlind
namespace Envelope
namespace HistoryBranchBias
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

theorem rootReach (u : Solo n U) (t : Fin n → Bool)
    (h : Envelope.Sum (via U s) w 1 k) : ∃ i, Envelope.Sum (via U t) w 1 i := by
  induction w generalizing k with
  | nil => exact ⟨0,rfl⟩
  | cons x w ih =>
    obtain ⟨i,j,p,q,rfl⟩ := h
    obtain ⟨a,z⟩ := Leaves.pass (sep u s)
      (fun i j _ _ => (reaches s t i j).mp)
      (show Leaves.Vis (visible n) U 1 from .inl (by unfold visible;omega))
      (show Reach (via U s) x 1 from ⟨_,p⟩)
    obtain ⟨b,v⟩ := ih q
    exact ⟨a+b,a,b,z,v,rfl⟩

theorem forward (u : Solo n U) (f : ¬Favors n U) (t : Fin n → Bool)
    (h : Picks (via U s) w c) : Picks (via U t) w c := by
  obtain ⟨l,k,b⟩ := h
  refine ⟨l,?_⟩
  by_cases d : c=1
  · subst c
    obtain ⟨_,z⟩ := rootReach u t b.1
    obtain ⟨y,j,m⟩ := attain z
    by_cases e : y=1
    · subst y; exact ⟨j,m⟩
    exact False.elim (e (Envelope.unique (stable u f s e (by omega) m) b).1)
  exact ⟨k,stable u f t d (by omega) b⟩

theorem blind (u : Solo n U) (f : ¬Favors n U) (s t : Fin n → Bool)
    (o : Over (fun x => visible n x ∨ U.fresh x) w) :
    Same (via U s) (via U t) w := by
  have e := HistoryBranchLimit.reductions
    (show Leaves.ReachEq (visible n) (graph s).row (graph t).row from
      fun x y _ _ => reaches s t x y) (sep u s) (sep u t) o
  have a (v : Word) (i : Nat) : Picks (via U s) v i ↔ Picks (via U t) v i :=
    ⟨forward u f t,forward u f s⟩
  refine ⟨e,a w,?_⟩
  unfold via
  rw [e]
  exact a _

#print axioms rootReach
#print axioms forward
#print axioms blind
end HistoryBranchBias
end Envelope
