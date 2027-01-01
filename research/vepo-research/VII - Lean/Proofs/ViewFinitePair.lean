import ViewFiniteKeys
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
def implies (a b : Bool) := !a || b

theorem implication {a b : Bool} : implies a b=true ↔ (a=true → b=true) := by
  cases a <;> cases b <;> decide

variable [DecidableEq K] [DecidableEq J]

def agrees (xs : List (Pattern n)) (key : Pattern n → K) (second : Pattern n → J) :=
  xs.all fun x => xs.all fun y => decide (key x=key y → second x=second y)

theorem localAgreement : agrees xs key second=true ↔ OnSample xs key second := by
  simp only [agrees,List.all_eq_true,decide_eq_true_eq,OnSample]

theorem globalAgreement : agrees (cube n) key second=true ↔ Coarsens key second := by
  simp only [agrees,List.all_eq_true,decide_eq_true_eq,Coarsens,HistoryBranchMask.listed,forall_const]

def pair (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (key : Pattern n → K) (second : Pattern n → J) :=
  ((cube n).all fun x => implies (ok x) (xs.any fun y => ok y && decide (key y=key x))) &&
    implies ((cube n).any ok) (implies (agrees xs key second)
      (agrees (cube n) key second && implies (agrees xs second key)
        (agrees (cube n) second key || (cube n).all fun x => (cube n).all fun y =>
          decide (ok x=true → ok y=true → second x=second y))))

theorem valid : pair xs ok key second=true ↔ Uniform E xs ok key second := by
  rw [ViewSample.law]
  simp only [pair,Bool.and_eq_true,List.all_eq_true,List.any_eq_true,implication,
    HistoryBranchMask.listed,forall_const,true_and,decide_eq_true_eq,Bool.or_eq_true,
    ViewSample.Adequate,Reaches,Constant,sampleCheck,localAgreement,OnSample,Coarsens]

#print axioms implication
#print axioms localAgreement
#print axioms globalAgreement
#print axioms valid
end HistoryFiniteComparison
end Envelope
