import ColdRepairReject
namespace Envelope
namespace HistoryColdRepair
open HistoryBranchRepair HistoryBranchBoundary HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

open Cache.SingletonTrace
variable {K : Type} {label : Label (Pattern n) E O} {key : Pattern n → K}
  {cap : Cap K} {b : Nat} {ys : List (Pattern n)}

variable [DecidableEq O] [DecidableEq K]

def accept (mode : Option Bool) (ts : List (List (Event (Pattern n) E)))
    (label : Label (Pattern n) E O) (key : Pattern n → K) (cap : Cap K) (b : Nat) :=
  (solve mode ts b).1 && Compile.test ts label key cap &&
    (conflict mode ts label key b).isNone

theorem law :
    accept mode ts label key cap b=true ↔ Joint mode ts label key cap b := by
  rw [joint,condition,accept,Bool.and_eq_true,Bool.and_eq_true,Compile.law,
    Option.isNone_iff_eq_none,clearLaw,and_assoc]
  rfl

theorem certified (p : accept mode ts label key cap b=true) :
    (solve mode ts b).2.length≤b ∧
    HistoryBranchDiagnosis.passes mode
      (HistoryBranchAugment.add ts (solve mode ts b).2)=true ∧
    Works (HistoryBranchAugment.add ts (solve mode ts b).2) label key cap ∧
    ∀ ys : List (Pattern n), HistoryBranchDiagnosis.passes mode
      (HistoryBranchAugment.add ts ys)=true → (solve mode ts b).2.length≤ys.length := by
  obtain ⟨q,w⟩ := joint.mp (law.mp p)
  obtain ⟨a,c,z⟩ := success q
  exact ⟨a,c,w,z⟩

theorem rejection :
    accept mode ts label key cap b=false ↔
      (solve mode ts b).1=false ∨ Compile.test ts label key cap=false ∨
        ∃ t, conflict mode ts label key b=some t := by
  cases h : conflict mode ts label key b <;> simp [accept,h]
  cases (solve mode ts b).1 <;> simp

#print axioms law
#print axioms certified
#print axioms rejection
end HistoryColdRepair
end Envelope
