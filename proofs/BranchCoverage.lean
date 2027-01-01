import BranchHiddenLaw
namespace Envelope
namespace HistoryBranchTrials
open HistoryBranchHidden HistoryBranchBias HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}
variable {us : List Extension} {m : Nat}

def Seen (us : List Extension) (q : Fin n) :=
  ∃ U∈us, ∃ x, Advantage n U x ∧ q.val+2∉U.parents x

def Identifies (n : Nat) (us : List Extension) :=
  ∀ s t : Fin n → Bool, (∀ U∈us, Agrees U s t) → s=t

theorem coverage (h : ∀ U∈us, Solo n U) (s t : Fin n → Bool) :
    (∀ U∈us, Agrees U s t) ↔ ∀ q, Seen us q → s q=t q := by
  constructor
  · rintro e q ⟨U,r,x,a,p⟩
    exact (mask (h U r) a s t).mp (e U r) q p
  intro b U r
  by_cases z : Favors n U
  · obtain ⟨x,a⟩ := z
    exact (mask (h U r) a s t).mpr fun q p => b q ⟨U,r,x,a,p⟩
  exact fun _ o => (blind (h U r) z s t o).2.2

theorem allBits (h : ∀ U∈us, Solo n U) :
    Identifies n us ↔ ∀ q : Fin n, Seen us q := by
  constructor
  · intro f q
    apply Classical.byContradiction
    intro e
    have d := f (fun _ => false) (fun j => decide (j=q))
    have r : (fun _ : Fin n => false)=(fun j => decide (j=q)) := by
      apply d
      apply (coverage h _ _).mpr
      intro j u
      have a : j≠q := fun b => e (b ▸ u)
      simp [a]
    have := congrFun r q
    simp at this
  intro a s t b
  exact funext (fun q => (coverage h s t).mp b q (a q))

#print axioms coverage
#print axioms allBits
end HistoryBranchTrials
end Envelope
