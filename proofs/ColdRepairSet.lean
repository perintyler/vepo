import BranchRepairLaw
import SingletonTraceCases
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

def writes (E : Type) (xs : List (Pattern n)) :=
  xs.map (fun x => (Except.ok x : Except E (Pattern n)))

theorem sameTrace (ts : List (List (Event (Pattern n) E))) (xs : List (Pattern n)) :
    HistoryBranchAugment.add ts xs = augmented ts (writes E xs) := by
  simp [HistoryBranchAugment.add,augmented,writes,Function.comp_def]

def Works (ts : List (List (Event (Pattern n) E))) (label : Label (Pattern n) E O)
    (key : Pattern n → K) (cap : Cap K) :=
  ∃ u, Follows (corpus ts) label key cap u

theorem condition :
    Works (HistoryBranchAugment.add ts xs) label key cap ↔
      Works ts label key cap ∧
      Guard (corpus ts) (fun r => r∈writes E xs) label key := by
  rw [sameTrace,Works,extended,SingletonTrace.law]
  rfl

theorem fewer (m : xs ⊆ ys) (a : Works (HistoryBranchAugment.add ts ys) label key cap) :
    Works (HistoryBranchAugment.add ts xs) label key cap := by
  obtain ⟨p,q⟩ := condition.mp a
  refine condition.mpr ⟨p,?_⟩
  intro r h
  obtain ⟨x,v,rfl⟩ := List.mem_map.mp h
  exact q _ (List.mem_map_of_mem (m v))

def Joint (mode : Option Bool) (ts : List (List (Event (Pattern n) E)))
    (label : Label (Pattern n) E O) (key : Pattern n → K) (cap : Cap K) (b : Nat) :=
  ∃ xs : List (Pattern n), xs.length≤b ∧
    HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add ts xs)=true ∧
    Works (HistoryBranchAugment.add ts xs) label key cap

theorem joint :
    Joint mode ts label key cap b ↔ (solve mode ts b).1=true ∧
      Works (HistoryBranchAugment.add ts (solve mode ts b).2) label key cap := by
  constructor
  · rintro ⟨xs,h,p,a⟩
    exact ⟨(HistoryBranchRepair.law _ _ _).mpr ⟨xs,h,p⟩,
      fewer (HistoryBranchRepair.forced mode ts (b+1) p) a⟩
  rintro ⟨p,a⟩
  obtain ⟨h,r,_⟩ := success p
  exact ⟨_,h,r,a⟩

#print axioms sameTrace
#print axioms condition
#print axioms fewer
#print axioms joint
end HistoryColdRepair
end Envelope
