import ViewHitRepair
namespace Envelope
namespace HistoryHitRepair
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

def blank (n : Nat) : Pattern n := fun _ => false
def fullMask (n : Nat) : Pattern n := fun _ => true

def coldT : List (Event (Pattern 1) Unit) := [(.ok (blank 1),false)]
def hotT : List (Event (Pattern 1) Unit) := coldT ++ [(.ok (blank 1),true)]

def costs (ts : List (List (Event (Pattern n) Unit))) :=
  [none,some false,some true].map (fun m => (needs m ts).length)

theorem promotion :
    ViewInterval.accepts [coldT] [hotT] HistoryGroupPanel.pack coldT SingletonTrace.enough 0=true ∧
    ViewInterval.accepts [coldT] [hotT] HistoryGroupPanel.pack coldT SingletonTrace.enough 1=false ∧
    costs [coldT]=[0,0,0] ∧ costs [coldT,hotT]=[1,1,1] := by
  decide +kernel

def oldT : List (Event (Pattern 3) Unit) :=
  [(.ok (blank 3),false),(.ok (blank 3),true)]

def newT : List (Event (Pattern 3) Unit) :=
  [(.ok (fullMask 3),false),(.ok (fullMask 3),true)]

theorem collapse :
    ViewInterval.accepts [oldT] [newT] (fun _ => 0) oldT SingletonTrace.enough 1=true ∧
    ViewInterval.accepts [oldT] [newT] HistoryGroupPanel.pack oldT SingletonTrace.enough 1=false ∧
    (needs (some true) [oldT]).length=3 ∧ (needs (some true) [oldT,newT]).length=6 := by
  decide +kernel

#print axioms promotion
#print axioms collapse
end HistoryHitRepair
end Envelope
