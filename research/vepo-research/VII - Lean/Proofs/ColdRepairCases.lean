import ColdRepairLaw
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

def tiny : List (List (Event (Pattern 1) Unit)) :=
  HistoryBranchSize.sample (fun _ => false)

def hidden : Label (Pattern 1) Unit Nat := fun q _ => q.length

def shown : Label (Pattern 1) Unit Nat := fun q _ =>
  match q with
  | [(.ok x,_)] => if x 0 then 2 else 1
  | _ => 0

def status (g : Label (Pattern 1) Unit Nat) (b : Nat) :=
  [none,some false,some true].map fun m =>
    accept m tiny g HistoryGroupPanel.pack SingletonTrace.enough b

theorem casesLaw :
    Compile.test tiny hidden HistoryGroupPanel.pack SingletonTrace.enough=true ∧
    Compile.test tiny shown HistoryGroupPanel.pack SingletonTrace.enough=true ∧
    status hidden 1=[false,false,false] ∧ status shown 1=[true,true,true] ∧
    status shown 0=[false,false,false] := by
  decide +kernel

theorem reason :
    (conflict (some false) tiny hidden HistoryGroupPanel.pack 1).map HistoryGroupPanel.pack =
      some 1 := by decide +kernel

theorem impossible (c : Cap Nat) (b : Nat) :
    ¬Joint (some false) tiny hidden HistoryGroupPanel.pack c b := by
  have z := reason
  cases e : conflict (some false) tiny hidden HistoryGroupPanel.pack 1 with
  | none => rw [e] at z;cases z
  | some t =>
    rintro ⟨ys,_,p,q⟩
    exact (banned e).2 c ys p q

#print axioms casesLaw
#print axioms reason
#print axioms impossible
end HistoryColdRepair
end Envelope
