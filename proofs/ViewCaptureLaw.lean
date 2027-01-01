import ViewCapturePair
namespace Envelope
namespace HistoryCapture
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
variable [DecidableEq R]

theorem tests (r : Reads f) (o : LegalList n ws) :
    Captures f ws ↔ ∀ s t, s≠t → Pass E f ws (outside s t) :=
  ⟨fun a _ _ _ => (HistoryTripleSample.criterion r a).mpr (fun _ m => m),necessary r o⟩

theorem law (r : Reads f) (o : LegalList n ws) :
    (∀ s t, s≠t → Pass E f ws (outside s t)) ↔
      ∀ rev limited ok xs, Against U rev limited xs ok f ↔
        HistoryTripleSample.choose rev limited ok f ws ⊆ xs := by
  rw [← tests r o]
  exact ⟨fun a _ _ _ _ => HistoryTripleSample.criterion r a,fun h =>
    necessary (E:=U) r o (fun _ _ _ => (h false true _ _).mpr (fun _ m => m))⟩

theorem restricted (r : Reads f) (o : LegalList n ws) :
    (∀ s t, s≠t → Pass E f ws (outside s t)) ↔ ∀ ok, Pass U f ws ok := by
  rw [← tests r o]
  exact ⟨fun a _ => (HistoryTripleSample.criterion r a).mpr (fun _ m => m),
    fun h => necessary (E:=U) r o (fun _ _ _ => h _)⟩

def compare (f : Pattern n → Word → R) (ref probes : List Word) :=
  (cube n).all fun s => (cube n).all fun t =>
    !(HistoryTripleSample.check f ref s t) || HistoryTripleSample.check f probes s t

theorem calibrated (a : Captures f vs') (o : LegalList n ws) :
    compare f vs' ws=true ↔ Captures f ws := by
  simp only [compare,List.all_eq_true,HistoryBranchMask.listed,forall_const,
    Bool.or_eq_true,Bool.not_eq_true']
  constructor
  · intro h
    apply (HistoryTripleSample.agreement o).mpr
    intro x y
    refine ⟨HistoryTripleSample.sound o,fun b => ?_⟩
    have u := ((HistoryTripleSample.agreement a.1).mp a x y).mpr b
    exact (h x y).resolve_left (by simp [u])
  intro b s t
  cases m : HistoryTripleSample.check f vs' s t
  · exact .inl rfl
  exact .inr (((HistoryTripleSample.agreement o).mp b s t).mpr (HistoryTripleSample.sound a.1 m))

theorem calibration (r : Reads f) (a : Captures f vs') (o : LegalList n ws) :
    compare f vs' ws=true ↔ ∀ ok, Pass E f ws ok := by
  rw [calibrated a o,tests (E:=E) r o,restricted (U:=E) r o]

#print axioms tests
#print axioms law
#print axioms restricted
#print axioms calibrated
#print axioms calibration
end HistoryCapture
end Envelope
