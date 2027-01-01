import BranchRaw
namespace Envelope
namespace HistoryBranchBias
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

def Jointly (U : Extension) (s t : Fin n → Bool) :=
  ∀ w, Over (fun x => visible n x ∨ U.fresh x) w → Same (via U s) (via U t) w

theorem raw (u : Solo n U) (s t : Fin n → Bool) :
    Jointly U s t ↔ ¬Favors n U ∨ s=t := by
  constructor
  · intro j
    by_cases b : Favors n U
    · obtain ⟨x,a⟩ := b
      right
      funext q
      have o : Over (fun y => visible n y ∨ U.fresh y) (query q x) := by
        intro y h
        simp [query] at h
        rcases h with rfl|rfl|rfl
        · exact .inl (leaf q)
        · exact .inl (Nat.zero_le _)
        exact .inr a.1
      exact Bool.eq_iff_iff.mpr ((reads u a s q).symm.trans
        (((j _ o).2.1 1).trans (reads u a t q)))
    exact .inl b
  rintro (b|e)
  · exact fun _ => blind u b s t
  exact (HistoryBranches.law s t).mpr e _ u.1 (sep u s) (sep u t)

#print axioms raw
end HistoryBranchBias
end Envelope
