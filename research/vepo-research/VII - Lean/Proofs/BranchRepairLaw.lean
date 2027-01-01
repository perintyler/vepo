import BranchRepairCost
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

def solve (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (b : Nat) :=
  let xs := plan mode ts (b+1)
  (decide (xs.length≤b),xs)

theorem law (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (b : Nat) :
    (solve mode ts b).1=true ↔ Feasible mode ts b := by
  rw [budget]
  simp only [solve,decide_eq_true_eq,size]
  omega

theorem success {b : Nat} (h : (solve mode ts b).1=true) :
    (solve mode ts b).2.length≤b ∧
    HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add ts (solve mode ts b).2)=true ∧
    ∀ xs : List (Pattern n), HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add ts xs)=true →
      (solve mode ts b).2.length≤xs.length := by
  have p := (budget _ _ _).mp ((law _ _ _).mp h)
  refine ⟨of_decide_eq_true h,(finish _ _ _).mpr (by omega),?_⟩
  exact fun xs v => (quality mode ts (b+1)).1.length_le_of_subset (forced mode ts _ v)

theorem shortfall {b : Nat} (h : (solve mode ts b).1=false) :
    (solve mode ts b).2.Nodup ∧ (solve mode ts b).2.length=b+1 ∧
    ∀ xs : List (Pattern n), HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add ts xs)=true →
      (solve mode ts b).2 ⊆ xs := by
  refine ⟨(quality _ _ _).1,?_,fun _ v => forced _ _ _ v⟩
  simp only [solve,decide_eq_false_iff_not,size] at h ⊢
  omega

def preview (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (b : Nat) :=
  let z := solve mode ts b
  (z.1,z.2.map HistoryGroupPanel.pack)

theorem examples :
    preview (some true) HistoryBranchBoundary.simple 2=(false,[2,4,6]) ∧
    preview (some false) HistoryBranchBoundary.simple 3=(true,[2,4,6]) ∧
    preview none HistoryBranchBoundary.simple 0=(true,[]) := by
  decide +kernel

#print axioms law
#print axioms success
#print axioms shortfall
#print axioms examples
end HistoryBranchRepair
end Envelope
