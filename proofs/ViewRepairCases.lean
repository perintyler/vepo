import ViewRepairDecision
namespace Envelope
namespace HistoryViewRepair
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

variable {us : List (List (Event (Pattern n) E))} {anchor : List (Event (Pattern n) E)}
  {G : Nat → View K E → O}

open Cache.ViewLoop Cache.ViewShared Cache.ViewReset
variable {p : View K E → List K} {schedule : Label (Pattern n) E Nat}

open HistoryHitRepair

def fill : List (Event (Pattern 1) Unit) := [(.ok (fullMask 1),false)]
def badHit : List (Event (Pattern 1) Unit) := [(.ok (blank 1),true)]

def checkList (us : List (List (Event (Pattern 1) Unit))) (b : Nat) :=
  let result := report (some false) [coldT] us HistoryGroupPanel.pack coldT SingletonTrace.enough b
  (result.1.1,result.1.2.map HistoryGroupPanel.pack,result.2.map List.length)

theorem examples :
    checkList [] 0=(true,[],none) ∧
    checkList [hotT] 0=(false,[1],none) ∧
    checkList [hotT,fill] 0=(true,[],none) ∧
    checkList [hotT] 1=(true,[1],none) ∧
    checkList [badHit] 0=(false,[1],some 1) ∧
    checkList [badHit,fill] 0=(true,[],some 1) := by
  decide +kernel

theorem toggle :
    wins (some false) [coldT] [] HistoryGroupPanel.pack coldT SingletonTrace.enough 0=true ∧
    wins (some false) [coldT] [hotT] HistoryGroupPanel.pack coldT SingletonTrace.enough 0=false ∧
    wins (some false) [coldT] [hotT,fill] HistoryGroupPanel.pack coldT SingletonTrace.enough 0=true := by
  decide +kernel

#print axioms examples
#print axioms toggle
end HistoryViewRepair
end Envelope
