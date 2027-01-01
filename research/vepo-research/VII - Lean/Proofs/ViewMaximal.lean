import ViewFiniteExample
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
def Top (f : Pattern n → Word → R) (top : Script R) :=
  HistoryAdaptiveSample.Legal f top ∧ ∀ tree, HistoryAdaptiveSample.Legal f tree →
    Coarsens (record f top) (record f tree)

def Full (f : Pattern n → Word → R) (pool : List Word) :=
  LegalList n pool ∧ ∀ s t, EqualOn f s t pool →
    ∀ w, Over (HistoryBranchClass.allowed n) w → f s w=f t w

theorem fixedTop : Top f (HistoryAdaptiveSample.fixed pool) ↔ Full f pool := by
  constructor
  · rintro ⟨o,h⟩
    have a := o (HistoryBranchEdge.zero n)
    rw [fixedRoute] at a
    refine ⟨a,fun s t e w p => ?_⟩
    have b : HistoryAdaptiveSample.Legal f (HistoryAdaptiveSample.fixed [w]) :=
      fun _ => by rw [fixedRoute];simpa [LegalList] using p
    have m := h _ b s t (by rwa [HistoryAdaptiveSample.path,fixedRoute])
    rw [HistoryAdaptiveSample.path,fixedRoute] at m
    exact m w (by simp)
  rintro ⟨o,h⟩
  refine ⟨fun _ => by rwa [fixedRoute],fun tree p s t e => ?_⟩
  rw [HistoryAdaptiveSample.path,fixedRoute] at e
  exact HistoryAdaptiveSample.path.mpr fun w m => h s t e w (p s w m)

theorem enough (a : HistoryClassBasis.Complete f pool) : Full f pool := by
  refine ⟨a.1,fun s t e w p => ?_⟩
  apply Classical.byContradiction
  intro b
  obtain ⟨v,m,d,_⟩ := a.2 w p s t b
  exact d (e v m)

theorem existsTop (f : Pattern n → Word → R) :
    ∃ pool, Top f (HistoryAdaptiveSample.fixed pool) := by
  obtain ⟨pool,a,_⟩ := HistoryClassBasis.finite f
  exact ⟨pool,fixedTop.mpr (enough a)⟩

theorem admissible (a : Top f top) (h : HistoryAdaptiveSample.Allowed limited ok f tree) :
    HistoryAdaptiveSample.Allowed limited ok f top :=
  ⟨a.1,fun x m y e => h.2 x m y (a.2 tree h.1 x y e)⟩

theorem existence (a : Top f top) :
    (∃ t, HistoryAdaptiveSample.Allowed limited ok f t) ↔
      Identified (exempt limited ok) (record f top) :=
  ⟨fun ⟨_,h⟩ => (admissible a h).2,fun h => ⟨top,a.1,h⟩⟩

#print axioms fixedTop
#print axioms enough
#print axioms existsTop
#print axioms admissible
#print axioms existence
end HistoryMaximal
end Envelope
