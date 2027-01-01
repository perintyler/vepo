import ViewPrincipalGraph
namespace Envelope
namespace HistoryJointBasis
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
theorem cleanCost (a : n+3∈w) (p : reducedBit s w=true) (q : reducedBit t w=true) :
    losses s w=losses t w := by
  unfold losses
  apply congrArg List.sum
  rw [List.map_inj_left]
  intro y m
  unfold HistoryBranchRaw.penalty
  split
  · rfl
  split
  next h =>
    have b : extract n w ⟨y-2,by omega⟩=true := by
      simp [extract,a,show y-2+2=y by omega,m]
    rw [(zeros _ _).mp p _ b,(zeros _ _).mp q _ b]
  rfl

theorem cleanRaw (p : reducedBit s w=true) (q : reducedBit t w=true) :
    rawBit s w=rawBit t w := by
  by_cases a : n+3∈w
  · rw [rawBit,rawBit,cleanCost a p q]
  simp [rawBit,a]

def simple (g : Pattern n) := HistoryBranchTest.scan (positive g) 1

theorem simpleSupport (g : Pattern n) : extract n (simple g)=g := by
  funext i
  apply Bool.eq_iff_iff.mpr
  have a : n+3∈simple g := HistoryBranchTest.contains.mpr (.inr ⟨by decide,rfl⟩)
  simp only [extract,decide_eq_true_eq,a,true_and]
  rw [simple,HistoryBranchTest.contains]
  simp [positive,show i.val≠n+1 by omega]
  grind

theorem simpleRead (s g : Pattern n) (h : positive g≠[]) : bothBits s (simple g)=(clean s g,clean s g) := by
  rw [bothBits,simpleSupport]
  apply Prod.ext
  · apply Bool.eq_iff_iff.mpr
    change rawBit s (simple g)=true ↔ clean s g=true
    rw [HistoryBranchCorpus.compute,zeros]
    rw [simple,HistoryBranchTest.threshold s h (by decide),emptySide]
    simp [positive]
  rfl

#print axioms cleanCost
#print axioms cleanRaw
#print axioms simpleSupport
#print axioms simpleRead
end HistoryJointBasis
end Envelope
