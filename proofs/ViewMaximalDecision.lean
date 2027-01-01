import ViewMaximalScan
namespace Envelope
namespace HistoryMaximal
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
variable [DecidableEq R]

def testTop (rev limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) (pool : List Word) :=
  let k := record f (HistoryAdaptiveSample.fixed pool)
  implies (isolates (exempt limited ok) k) (inspect rev xs ok k)

theorem maximal (a : Full f pool) (h : separates f pool=false) :
    testTop rev limited xs ok f pool=true ↔ Against E rev limited xs ok f := by
  have d : ¬Coarsens (record f (HistoryAdaptiveSample.fixed pool)) id := by
    intro p
    have q : separates f pool=true := isolated.mpr (fun x _ y e => (p x y e).symm)
    exact Bool.false_ne_true (h.symm.trans q)
  rw [law (U:=E) (fixedTop.mpr a) d]
  simp only [testTop,implication,HistoryFiniteComparison.isolated,inspection (E:=E)]

def decideAgainst (rev limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) (pool : List Word) :=
  if separates f pool then
    (HistoryFiniteComparison.keys limited ok f pool).all (inspect rev xs ok)
  else testTop rev limited xs ok f pool

theorem decision (a : HistoryClassBasis.Complete f pool) :
    decideAgainst rev limited xs ok f pool=true ↔ Against E rev limited xs ok f := by
  unfold decideAgainst
  cases h : separates f pool
  · exact maximal (enough a) h
  exact scans a (HistoryFiniteComparison.rich a.1 h)

#print axioms maximal
#print axioms decision
end HistoryMaximal
end Envelope
