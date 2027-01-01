import BranchQuietWord
namespace Envelope
namespace HistoryBranchClass
open HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}
variable {w : Word}

def extract (n : Nat) (w : Word) : Pattern n :=
  fun q => decide (n+3∈w ∧ q.val+2∈w)

theorem strand (s : Pattern n) (p : n+3∈w) (y : Nat)
    (b : y=0 ∨ y=1 ∨ y=n+2) : y∉maxima (row2 s) w := by
  classical
  have a : Reach (row2 s) (n+3) y := by
    rcases b with rfl|rfl|rfl
    · exact ⟨_,toHub s⟩
    · exact ⟨_,toRoot s⟩
    exact ⟨1,.step (.inr rfl) (by simp [attach] : n+2∈(attach n).parents (n+3)) (.self (.inl rfl))⟩
  intro h
  exact of_decide_eq_true (List.mem_filter.mp h).2 (n+3) p (by omega) a

theorem terminal (s : Pattern n) (d : y=n+3 ∨ (2≤y ∧ y≤n+1))
    (z : Reach (row2 s) x y) : x=y := by
  obtain ⟨k,r⟩ := z
  cases r with
  | old h =>
    have := ((graph s).bound.2 _ _ _ h).2
    rcases paths h.2 with l|⟨l,_⟩|l
    · omega
    · have := HistoryBranches.two l;omega
    omega
  | self => rfl
  | @step x i _ j h p a =>
    rcases h with rfl|rfl
    · simp [attach] at p
      subst i
      have v := HistoryBranchPair.fromOld (Nat.zero_le _) a
      rcases paths v.2 with l|⟨l,_⟩|l
      · omega
      · have := HistoryBranches.two l;omega
      omega
    rcases d with rfl|d
    · rfl
    have := ends (show row2 s (n+3) y (j+1) from .step (.inr rfl) p a) d.2
    omega

#print axioms strand
#print axioms terminal
end HistoryBranchClass
end Envelope
