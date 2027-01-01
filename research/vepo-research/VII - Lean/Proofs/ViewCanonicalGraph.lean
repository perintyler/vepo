import ViewCanonicalMin
namespace Envelope
namespace HistoryCanonical
open HistoryJointBasis
open HistoryPrincipal
open HistoryMaximal
open HistoryFiniteComparison
open HistoryClassBasis
open HistoryAdaptiveStatic
open HistoryAdaptiveFocus
open HistoryAdaptiveCell
open HistoryTripleSample
open HistoryAdaptiveFiber
open HistoryAdaptiveReduced
open HistoryAdaptiveSample
open HistoryMenuPair
open HistoryTopMenu
open HistoryAllMenus
open HistoryMenuCatalog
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

open HistoryFaithRepair


open Cache.ViewProtected Cache.ViewMinimum HistoryBranchAdaptive
variable {ok : Pattern n → Bool} {J : Type} {second : Pattern n → J}


open Cache.ViewSample Cache.ViewSplit
variable {F : List Word → Pattern n → K} {rev : Bool}

attribute [local instance] bitDec


variable {gs : List (Pattern n)}

variable {allowed : List Word → Prop} {limited jnt : Bool} {vs' : List Word}


variable {tree : Transcript.Tree Word R Unit} {g' : Pattern n → Word → J}

variable {rel : Pattern n → Pattern n → Prop}

variable {dest : Script J} {k₁ : Pattern n → K} {k₂ : Pattern n → J}


variable {pool ref : List Word} {z : Pattern n}

variable {table : Pattern n → Option (Pattern n)}

variable {top : Script R}

variable {obs : Pattern n → Word → Bool}

variable {b' : Bool} {v' : Word}
theorem minimumIDs (s : Standard obs ref) (a : Match obs f) :
    HistoryClassBasis.Complete f (shortest obs ref) ∧
    ∀ pool, HistoryClassBasis.Complete f pool → (shortest obs ref).length≤pool.length := by
  have b : Match f obs := fun w o x y => (a w o x y).symm
  exact ⟨HistoryPrincipal.change a (optimal s).1,
    fun _ c => (optimal s).2 _ (HistoryPrincipal.change b c)⟩

theorem small :
    ((rawList 0).length,(redList 0).length)=(0,0) ∧
    ((rawList 2).length,(redList 2).length)=(4,3) ∧
    ((rawList 3).length,(redList 3).length)=(11,7) := by
  decide +kernel

variable [DecidableEq (Nat → Prop)]

theorem forward :
    validate limited xs ok rawBit (rawList n) reducedBit (redList n)=true ↔
      Cross E limited xs ok HistoryBranchRaw.raw answers :=
  bridge (rawMatch n) (reducedMatch n) HistoryAdaptiveSample.rawFamily.reads
    reducedReads (rawMin n).1 (redMin n).1

theorem reverse :
    validate limited xs ok reducedBit (redList n) rawBit (rawList n)=true ↔
      Cross E limited xs ok answers HistoryBranchRaw.raw :=
  bridge (reducedMatch n) (rawMatch n) reducedReads HistoryAdaptiveSample.rawFamily.reads
    (redMin n).1 (rawMin n).1

#print axioms minimumIDs
#print axioms small
#print axioms forward
#print axioms reverse
end HistoryCanonical
end Envelope
