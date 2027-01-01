import ViewFiniteLaw
namespace Envelope
namespace HistoryFiniteComparison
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
open HistoryTripleSample

theorem revelation : HistoryClassBasis.Complete reveal [[]] :=
  HistoryClassBasis.copy (by simp [LegalList,Over]) fun _ _ => ⟨[],by simp,fun _ => rfl⟩

theorem target : HistoryClassBasis.Complete HistoryCapture.singleton probes := by
  apply HistoryClassBasis.copy HistoryTripleSample.safe
  intro w _
  by_cases a : w=pairWord (0 : Fin 2) ∨ w=pairWord (1 : Fin 2)
  · exact ⟨w,by simp [probes,pairWord] at *;grind,fun _ => rfl⟩
  simp only [not_or] at a
  exact ⟨[],by simp [probes],fun _ => by simp [HistoryCapture.singleton,pairWord] at *;grind⟩

theorem checks :
    separates reveal [[]]=true ∧ separates HistoryCapture.singleton probes=true ∧
    validate false rows permitOne reveal [[]] HistoryCapture.singleton []=true ∧
    validate false rows permitOne reveal [[]] HistoryCapture.singleton [[]]=false := by
  decide +kernel

theorem noTransfer (E : Type) :
    ¬Cross E false rows permitOne reveal HistoryCapture.singleton := by
  intro a
  have h := required HistoryTripleSample.rich
    (HistoryFiniteComparison.rich target.1 checks.2.1) revelation.1
      (show LegalList 2 [[]] by simp [LegalList,Over]) a
  exact Bool.false_ne_true (checks.2.2.2.symm.trans h)

#print axioms revelation
#print axioms target
#print axioms checks
#print axioms noTransfer
end HistoryFiniteComparison
end Envelope
