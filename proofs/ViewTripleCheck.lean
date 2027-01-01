import ViewFiberLaw
namespace Envelope
namespace HistoryTripleSample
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
def Split (f : Pattern n → Word → R) (s t u : Pattern n) (w : Word) :=
  f s w=f t w ∧ f s w≠f u w

def Basis (f : Pattern n → Word → R) (ws : List Word) :=
  LegalList n ws ∧ ∀ s t u, s≠t → (∃ w, Over (HistoryBranchClass.allowed n) w ∧ Split f s t u w) →
    ∃ w∈ws, Split f s t u w

def Captures (f : Pattern n → Word → R) (ws : List Word) :=
  LegalList n ws ∧ ∀ s t, Two f s t → ∀ u, u≠s → u≠t → ∃ w∈ws, Split f s t u w

theorem weaken (a : Basis f ws) : Captures f ws :=
  ⟨a.1,fun x y h z p q => a.2 x y z h.1 ((HistoryAdaptiveFiber.test.mp h).2 z p q)⟩

variable [DecidableEq R]

def check (f : Pattern n → Word → R) (ws : List Word) (s t : Pattern n) :=
  decide (s≠t) && (cube n).all fun u =>
    decide (u=s) || decide (u=t) || ws.any fun w => decide (f s w=f t w) && decide (f s w≠f u w)

theorem checked :
    check f ws s t=true ↔ s≠t ∧ ∀ u, u≠s → u≠t → ∃ w∈ws, Split f s t u w := by
  simp only [check,List.all_eq_true,HistoryBranchMask.listed,Bool.and_eq_true,
    Bool.or_eq_true,List.any_eq_true,decide_eq_true_iff,Split]
  apply and_congr_right
  intro _
  constructor
  · intro h u a b
    exact (h u trivial).resolve_left (fun p => p.elim a b)
  intro h u _
  by_cases p : u=s ∨ u=t
  · exact .inl p
  exact .inr (h u (fun a => p (.inl a)) (fun b => p (.inr b)))

theorem sound (o : LegalList n ws) (h : check f ws s t=true) : Two f s t := by
  obtain ⟨d,a⟩ := checked.mp h
  refine HistoryAdaptiveFiber.test.mpr ⟨d,fun u p q => ?_⟩
  obtain ⟨w,m,l⟩ := a u p q
  exact ⟨w,o w m,l⟩

theorem agreement (o : LegalList n ws) :
    Captures f ws ↔ ∀ s t, check f ws s t=true ↔ Two f s t :=
  ⟨fun h s t => ⟨sound o,fun p => checked.mpr ⟨p.1,h.2 s t p⟩⟩,
    fun h => ⟨o,fun s t p => (checked.mp ((h s t).mpr p)).2⟩⟩

#print axioms weaken
#print axioms checked
#print axioms sound
#print axioms agreement
end HistoryTripleSample
end Envelope
