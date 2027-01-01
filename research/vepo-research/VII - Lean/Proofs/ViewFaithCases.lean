import ViewFaithGlobal
namespace Envelope
namespace HistoryFaithRepair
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

open HistoryViewRepair Cache.Recode
variable {vs : List (List (Event (Pattern n) E))}

open HistoryHitRepair

def oneWord := [pairWord (⟨0,by decide⟩ : Fin 1)]
def cost : Cap (List Bool) := ⟨1,1,fun _ => 1⟩

theorem legal : LegalList 1 oneWord := by
  intro w m
  rw [List.mem_singleton.mp m]
  exact allowedPair _

def compareMenu (ws : List Word) :=
  let k := replies (n:=1) rawBit ws
  (wins (some true) [coldT] [hotT] k coldT cost 1,
    verify (some true) [coldT] [hotT] k coldT cost 1,
    (clash [coldT,hotT] k (solve (some true) [coldT,hotT] 1).2).map
      fun p => (HistoryGroupPanel.pack p.1,HistoryGroupPanel.pack p.2))

theorem alias :
    compareMenu []=(true,false,some (0,1)) ∧
    compareMenu oneWord=(true,true,none) := by
  decide +kernel

theorem separates : Global [coldT,hotT] HistoryBranchRaw.raw oneWord := by
  have v : verify (some true) [coldT] [hotT] (replies rawBit oneWord) coldT cost 1=true :=
    congrArg (fun r => r.2.1) alias.2
  have a : coldT ∈ [coldT] := by simp
  exact ((rawLaw a legal cost).mp ((verifyLaw a).mp v)).2

#print axioms legal
#print axioms alias
#print axioms separates
end HistoryFaithRepair
end Envelope
