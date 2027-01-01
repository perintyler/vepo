import BranchRepairSteps
namespace Envelope
namespace HistoryBranchRepair
open HistoryBranchBoundary HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence
  Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
  Cache.Compile Cache.BudgetCompare
variable {E O U : Type} {ts : List (List (Event (Pattern n) E))}

variable {D : List (Pattern n)} {rawOnly : Bool}

variable {mode : Option Bool} {xs : List (Pattern n)}

theorem finish (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (b : Nat) :
    HistoryBranchDiagnosis.passes mode
      (HistoryBranchAugment.add ts (plan mode ts b))=true ↔ (needs mode ts).length≤b := by
  rw [addition]
  obtain ⟨d,p⟩ := quality mode ts b
  have q := size mode ts b
  constructor
  · intro a
    have z := (nodup _ _).length_le_of_subset a
    omega
  intro a x h
  apply Classical.byContradiction
  intro z
  have m : x :: plan mode ts b ⊆ needs mode ts := by
    intro y u
    rcases List.mem_cons.mp u with rfl|r
    · exact h
    exact p r
  have w := (List.nodup_cons.mpr ⟨z,d⟩).length_le_of_subset m
  rw [List.length_cons] at w
  omega

def Feasible (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (b : Nat) :=
  ∃ xs : List (Pattern n), xs.length≤b ∧
    HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add ts xs)=true

theorem budget (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (b : Nat) :
    Feasible mode ts b ↔ (needs mode ts).length≤b := by
  constructor
  · rintro ⟨xs,h,p⟩
    exact Nat.le_trans ((nodup _ _).length_le_of_subset ((addition _ _ _).mp p)) h
  intro p
  exact ⟨_,p,(addition _ _ _).mpr (fun _ h => h)⟩

theorem forced (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (b : Nat)
    (p : HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add ts xs)=true) :
    plan mode ts b ⊆ xs :=
  fun _ h => (addition _ _ _).mp p ((quality mode ts b).2 h)

#print axioms finish
#print axioms budget
#print axioms forced
end HistoryBranchRepair
end Envelope
