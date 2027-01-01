import ColdRepairCases
import PastViewPreview
namespace Envelope
namespace HistoryPastRepair
open HistoryColdRepair Cache.PastView HistoryBranchRepair HistoryBranchBoundary HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

theorem feasible (a : Remembers label key) :
    Works (HistoryBranchAugment.add ts xs) label key cap ↔ Works ts label key cap := by
  rw [HistoryColdRepair.Works,HistoryColdRepair.Works,sameTrace,extended]
  exact PastView.law (safe a)

theorem law (a : Remembers label key) :
    HistoryColdRepair.Joint mode ts label key cap b ↔
      (solve mode ts b).1=true ∧ Works ts label key cap :=
  HistoryColdRepair.joint.trans (and_congr_right fun _ => feasible a)

theorem previewLaw (d : Nat) :
    HistoryColdRepair.Joint mode ts (observe key d) key cap b ↔
      HistoryBranchRepair.Feasible mode ts b ∧ Works ts (observe key d) key cap := by
  rw [law (remembersPast key d),HistoryBranchRepair.law]

theorem compact [DecidableEq O] [DecidableEq K] (a : Remembers label key) :
    accept mode ts label key cap b =
      ((solve mode ts b).1 && Compile.test ts label key cap) := by
  apply Bool.eq_iff_iff.mpr
  rw [HistoryColdRepair.law,law a,Bool.and_eq_true,Compile.law]
  rfl

#print axioms feasible
#print axioms law
#print axioms previewLaw
#print axioms compact
end HistoryPastRepair
end Envelope
