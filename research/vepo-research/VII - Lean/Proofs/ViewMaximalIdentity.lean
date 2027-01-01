import ViewMaximal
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
variable [DecidableEq K] [DecidableEq J]

theorem forward (a : Coarsens key second) (d : ¬Coarsens key id)
    (h : Uniform E xs ok key id) : Uniform U xs ok second id := by
  obtain ⟨r,t⟩ := ViewSample.law.mp h
  apply ViewSample.law.mpr
  constructor
  · intro x m
    obtain ⟨y,p,q,e⟩ := r x m
    exact ⟨y,p,q,a _ _ e⟩
  intro z p
  have c := ViewProtected.clear.mp p
  exact (d (t z (ViewProtected.clear.mpr (fun x m y b e => c x m y b (a _ _ e)))).1).elim

theorem reverse (a : Coarsens key second) (d : ¬Coarsens key id)
    (h : Uniform E xs ok id key) : Uniform U xs ok id second := by
  obtain ⟨r,t⟩ := ViewSample.law.mp h
  apply ViewSample.law.mpr
  refine ⟨r,fun z _ => ⟨fun _ _ e => congrArg _ e,fun p => .inr ?_⟩⟩
  have c := ViewProtected.clear.mp p
  have b := ((t z ViewProtected.coherent).2
    (ViewProtected.clear.mpr (fun x m y b e => c x m y b (a _ _ e)))).resolve_left d
  exact fun x y u v => a x y (b x y u v)

variable [DecidableEq R]

theorem law (a : Top f top) (d : ¬Coarsens (record f top) id) :
    Against E rev limited xs ok f ↔
      (Identified (exempt limited ok) (record f top) →
        if rev then Uniform U xs ok id (record f top) else Uniform U xs ok (record f top) id) := by
  constructor
  · intro h i
    have t := h top ⟨a.1,i⟩
    cases rev <;> exact ViewSample.law.mpr (ViewSample.law.mp t)
  intro h tree b
  have t := h (admissible a b).2
  cases rev
  · exact forward (a.2 tree b.1) d t
  exact reverse (a.2 tree b.1) d t

#print axioms forward
#print axioms reverse
#print axioms law
end HistoryMaximal
end Envelope
