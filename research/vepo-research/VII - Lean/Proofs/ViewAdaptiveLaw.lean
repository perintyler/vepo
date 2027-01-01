import ViewAdaptiveLocal
namespace Envelope
namespace HistoryAdaptiveSample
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
variable [DecidableEq R]

def Against (E : Type) (rev limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) :=
  ∀ tree, Allowed limited ok f tree →
    if rev then Uniform E xs ok id (record f tree) else Uniform E xs ok (record f tree) id

def Change (E : Type) (limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) :=
  ∀ tree, Allowed limited ok f tree → ∀ dest, Allowed limited ok f dest →
    Uniform E xs ok (record f tree) (record f dest)

theorem law (r : Family f rel) :
    Against E rev limited xs ok f ↔
      Contains xs ok ∧ (Need rev ok → Endpoints xs (exempt limited ok) rel) := by
  rw [← exactEdges r]
  constructor
  · intro h
    obtain ⟨tree,o,a⟩ := available (limited:=limited) (ok:=ok) r.reads
    have i : Identified ok (record f tree) := fun x _ y e => (a x y e).symm
    have v := h tree o
    have c : Contains xs ok := by
      cases rev
      · exact ((ViewProtected.forward i).mp v).1
      exact ((ViewProtected.reverse i).mp v).1
    exact ⟨c,fun b t u => (covered c).mp (h t u) b⟩
  exact fun h t u => (covered h.1).mpr (fun b => h.2 b t u)

theorem changes (r : Family f rel) :
    Change E limited xs ok f ↔ Against U false limited xs ok f := by
  rw [law r]
  constructor
  · intro h
    obtain ⟨t,o,a⟩ := available (limited:=limited) (ok:=ok) r.reads
    have i : Identified ok (record f t) := fun x _ y e => (a x y e).symm
    refine ⟨(containsIff i).mp (ViewSample.law.mp (h t o t o)).1,?_⟩
    intro b
    apply (exactEdges r).mp
    intro tree l d x y e
    have k : OnSample xs (record f tree) (record f t) :=
      fun u m v q z => congrArg _ (d u m v q z)
    exact a _ _ (((ViewSample.law.mp (h tree l t o)).2 b (sampleCheck.mpr k)).1 x y e)
  rintro ⟨c,g⟩ tree o dest l
  apply ViewSample.law.mpr
  exact ⟨fun x m => ⟨x,c x m,m,rfl⟩,fun b p =>
    ⟨liftImplication (loaded r (g b) o) (sampleCheck.mp p),
      fun q => .inl (liftImplication (loaded r (g b) l) (sampleCheck.mp q))⟩⟩

#print axioms law
#print axioms changes
end HistoryAdaptiveSample
end Envelope
