import ViewStaticRoute
namespace Envelope
namespace HistoryAdaptiveStatic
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

theorem transfer {a : Pattern n → O} {b : Pattern n → R}
    [DecidableEq K] [DecidableEq J] [DecidableEq O] [DecidableEq R]
    (p : Same key a) (q : Same second b) :
    Uniform E xs ok key second ↔ Uniform U xs ok a b := by
  unfold Same at p q
  simp only [ViewSample.law,ViewSample.Adequate,sampleCheck,Reaches,OnSample,Coarsens,Constant,p,q]

variable [DecidableEq R] [DecidableEq J]

def Static (E : Type) (limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) (g : Pattern n → Word → J) :=
  ∀ s ws, Ready limited ok f s ws → ∀ t vs, Ready limited ok g t vs →
    Uniform E xs ok (pinKey f s ws) (pinKey g t vs)

theorem law (r : HistoryAdaptiveCell.Rich f) (q : HistoryAdaptiveCell.Rich g') :
    Static E limited xs ok f g' ↔ Cross U limited xs ok f g' := by
  rw [← HistoryAdaptiveFocus.law (E:=U) r q]
  constructor
  · intro h tree a dest b
    obtain ⟨s,w,l,e⟩ := describe a
    obtain ⟨t,v,m,i⟩ := describe b
    exact (transfer e i).mpr (h s w l t v m)
  intro h s w l t v m
  obtain ⟨tree,a,e⟩ := realize r l
  obtain ⟨dest,b,i⟩ := realize q m
  exact (transfer e i).mp (h tree a dest b)

#print axioms transfer
#print axioms law
end HistoryAdaptiveStatic
end Envelope
