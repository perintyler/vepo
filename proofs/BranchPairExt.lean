import BranchBudget
namespace Envelope
namespace HistoryBranchPair
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

def attach (n : Nat) : Extension :=
  ⟨fun x => x=n+2 ∨ x=n+3,fun x => if x=n+2 then [0] else [n+2,1]⟩

abbrev row2 (s : Fin n → Bool) := Path (attach n) (graph s).row

theorem valid (s : Fin n → Bool) :
    Legal (visible n) (attach n) ∧ Separate (visible n) (graph s).row (attach n) ∧
      Arms.Size (attach n) 2 ∧ Prune.Narrow (attach n) 2 := by
  refine ⟨⟨⟨n+4,?_⟩,⟨id,?_⟩⟩,⟨?_,?_⟩,⟨[n+2,n+3],by simp,?_⟩,?_⟩
  · simp [attach]
  · intro x hx y e
    simp [attach,visible] at *
    split at e <;> simp at e <;> omega
  · simp [visible,attach]
    omega
  · intro x c k h
    refine ⟨h.1,?_⟩
    have := (graph s).bound.2 x c k h
    simp [attach]
    omega
  · simp [attach]
  intro x _
  simp [attach]
  split <;> simp

theorem fromOld (p : visible n x) (r : row2 s x c k) : (graph s).row x c k := by
  cases r with
  | old z => exact z
  | self h | step h => exact False.elim ((valid s).2.1.1 x p h)

theorem toHub (s : Fin n → Bool) : row2 s (n+3) 0 2 :=
  .step (.inr rfl) (by simp [attach] : n+2∈(attach n).parents (n+3))
    (.step (.inl rfl) (by simp [attach] : 0∈(attach n).parents (n+2))
      (.old ⟨Nat.zero_le _,.self _⟩))

theorem toRoot (s : Fin n → Bool) : row2 s (n+3) 1 1 :=
  .step (.inr rfl) (by simp [attach] : 1∈(attach n).parents (n+3))
    (.old ⟨by unfold visible;omega,.self _⟩)

#print axioms valid
#print axioms fromOld
#print axioms toHub
#print axioms toRoot
end HistoryBranchPair
end Envelope
