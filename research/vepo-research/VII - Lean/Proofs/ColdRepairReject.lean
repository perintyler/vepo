import ColdRepairSet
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

def blocked (ts : List (List (Event (Pattern n) E))) (label : Label (Pattern n) E O)
    (key : Pattern n → K) (x : Pattern n) :=
  !(allows ts [.ok x] label key)

def conflict (mode : Option Bool) (ts : List (List (Event (Pattern n) E)))
    (label : Label (Pattern n) E O) (key : Pattern n → K) (b : Nat) :=
  (solve mode ts b).2.find? (blocked ts label key)

theorem clearLaw :
    conflict mode ts label key b=Option.none ↔
      Guard (corpus ts) (fun r => r∈writes E (solve mode ts b).2) label key := by
  rw [← allowsLaw,conflict,List.find?_eq_none]
  simp [blocked,allows,writes]

theorem banned (h : conflict mode ts label key b=some t) :
    t∈needs mode ts ∧
      ∀ (d : Cap K) (ys : List (Pattern n)),
        HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add ts ys)=true →
        ¬Works (HistoryBranchAugment.add ts ys) label key d := by
  have m := (quality mode ts (b+1)).2 (List.mem_of_find?_eq_some h)
  refine ⟨m,?_⟩
  intro d ys p w
  have v := (addition _ _ _).mp p m
  have u := fewer (xs:=[t]) (by simpa) w
  have z : allows ts [.ok t] label key=true := allowsLaw.mpr (condition.mp u).2
  have r := List.find?_some h
  simp [blocked,z] at r

#print axioms clearLaw
#print axioms banned
end HistoryColdRepair
end Envelope
