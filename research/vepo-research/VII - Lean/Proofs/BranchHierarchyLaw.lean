import BranchProjectionRepair
namespace Envelope
namespace HistoryBranchHierarchy
open HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

open HistoryBranchAdaptive HistoryBranchSupport
variable {gs : List (Pattern n)}

theorem chain (ts : List (List (Event (Pattern n) E))) :
    reduced ts ⊆ missing false ts ∧ missing false ts ⊆ missing true ts := by
  have j := (HistoryBranchAugment.law ts (missing false ts)).2.mpr (fun _ p => p)
  have r := (HistoryBranchAugment.law ts (missing true ts)).1.mpr (fun _ p => p)
  exact ⟨(repair _).mp (nested.2 j),(HistoryBranchAugment.law ts _).2.mp (nested.1 r)⟩

theorem law (ts : List (List (Event (Pattern n) E))) (l : List (Pattern n)) :
    (Complete (add ts l) answers ↔ reduced ts ⊆ l) ∧
    (Complete (add ts l) answer ↔ missing false ts ⊆ l) ∧
    (Complete (add ts l) HistoryBranchRaw.raw ↔ missing true ts ⊆ l) :=
  ⟨repair l,(HistoryBranchAugment.law ts l).2,(HistoryBranchAugment.law ts l).1⟩

def pairTrace : List (List (Event (Pattern 3) Unit)) :=
  let x := HistoryBranchJoint.point (⟨0,by decide⟩ : Fin 3)
  let y := sameBit 3 true
  [[(.ok x,false),(.ok y,false),(.ok x,true),(.ok y,true)]]

def results (ts : List (List (Event (Pattern n) E))) :=
  [reduced ts,missing false ts,missing true ts].map fun l => l.map HistoryGroupPanel.pack

theorem exampleTrace : results pairTrace=[[3,5,6],[2,3,4,5,6],[0,2,3,4,5,6]] := by
  decide +kernel

#print axioms chain
#print axioms law
#print axioms exampleTrace
end HistoryBranchHierarchy
end Envelope
