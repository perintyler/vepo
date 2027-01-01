import ViewCellExample
namespace Envelope
namespace HistoryAdaptiveFocus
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
def Thin (k : Pattern n → K) :=
  ∀ x y u v, x≠y → u≠v → k x=k y → k u=k v → k x=k u

def Pins (k q : Pattern n → K) (s : Pattern n) :=
  ∀ x y, q x=q y ↔ x=y ∨ (k s=k x ∧ k s=k y)

theorem finer {q : Pattern n → K} (h : Pins key q s) : Coarsens q key := by
  intro x y e
  rcases (h _ _).mp e with rfl|⟨a,b⟩
  · rfl
  exact a.symm.trans b

theorem thin {q : Pattern n → K} (h : Pins key q s) : Thin q := by
  intro x y u v d z e l
  exact (h x u).mpr (.inr ⟨(((h x y).mp e).resolve_left d).1,
    (((h u v).mp l).resolve_left z).1⟩)

def Checked (limited : Bool) (ok : Pattern n → Bool) (f : Pattern n → Word → R)
    (tree : Script R) :=
  HistoryAdaptiveSample.Allowed limited ok f tree ∧ Thin (record f tree)

def Compare (E : Type) (limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    [DecidableEq R] [DecidableEq J] (f : Pattern n → Word → R) (g : Pattern n → Word → J) :=
  ∀ t, Checked limited ok f t → ∀ u, Checked limited ok g u →
    Uniform E xs ok (record f t) (record g u)

theorem identity (r : HistoryAdaptiveCell.Rich f) :
    ∃ t, Checked limited ok f t ∧ Coarsens (record f t) id := by
  obtain ⟨t,o,h⟩ := r
  exact ⟨t,⟨⟨o,fun x _ y e => (h x y e).symm⟩,
    fun x y _ _ d _ e _ => (d (h x y e)).elim⟩,h⟩

theorem focus [DecidableEq R] (r : HistoryAdaptiveCell.Rich f)
    (a : HistoryAdaptiveSample.Allowed limited ok f tree) (s : Pattern n) :
    ∃ t, Checked limited ok f t ∧ Pins (record f tree) (record f t) s := by
  obtain ⟨tail,o,i⟩ := r
  let t := refineTree f (route f tree s) s tail
  have b : Pins (record f tree) (record f t) s := by
    intro x y
    rw [HistoryAdaptiveSample.path (s:=s) (t:=x),HistoryAdaptiveSample.path (s:=s) (t:=y)]
    exact cut i
  exact ⟨t,⟨⟨HistoryAdaptiveFiber.legal (a.1 s) o,fun x m y e =>
    a.2 x m y (finer b _ _ e)⟩,thin b⟩,b⟩

#print axioms finer
#print axioms thin
#print axioms identity
#print axioms focus
end HistoryAdaptiveFocus
end Envelope
