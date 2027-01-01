import BranchScheme
namespace Envelope
namespace HistoryBranchAdaptive
open Transcript HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}
variable {w : Word}
variable {m : Nat}

def Worst (s : Pattern n) (m : Nat) :=
  ∃ r, Decides s r ∧ ∀ u : Pattern n, (Transcript.trace (answers u) r).length≤m

def Target (s : Pattern n) (m : Nat) :=
  ∃ r, Decides s r ∧ (Transcript.trace (answers s) r).length≤m

theorem build (s : Pattern n) : Worst s (codes s).length := by
  refine ⟨run s (menu s),fun u => ?_,fun u => ?_⟩
  · obtain ⟨a,_,b⟩ := trial s u (menu s)
    exact ⟨a,b.trans ⟨upper s u,fun z => z ▸ rfl⟩⟩
  have h := (trial s u (menu s)).2.1
  rw [show (menu s).length=(codes s).length by simp [menu]] at h
  exact h

theorem weak (h : Worst s m) : Target s m :=
  let ⟨r,a,b⟩ := h
  ⟨r,a,b s⟩

theorem strong (h : Target s m) : (codes s).length≤m :=
  let ⟨r,a,b⟩ := h
  Nat.le_trans (cost r a) b

theorem law (s : Pattern n) (m : Nat) :
    (Worst s m ↔ Target s m) ∧
    (Target s m ↔ (positive s).length + (if (List.finRange n).all s then 0 else 1) ≤ m) := by
  have v (b : (codes s).length≤m) : Worst s m := by
    obtain ⟨r,a,c⟩ := build s
    exact ⟨r,a,fun u => Nat.le_trans (c u) b⟩
  rw [← HistoryBranchPool.cardinal s]
  exact ⟨⟨weak,fun h => v (strong h)⟩,strong,fun b => weak (v b)⟩

#print axioms build
#print axioms weak
#print axioms strong
#print axioms law
end HistoryBranchAdaptive
end Envelope
