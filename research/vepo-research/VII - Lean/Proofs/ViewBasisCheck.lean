import ViewBasisFinite
namespace Envelope
namespace HistoryClassBasis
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
theorem transitive (a : Complete f ref) (o : LegalList n pool) :
    Complete f pool ↔ ∀ w∈ref, Refines f pool w := by
  refine ⟨fun h w m => h.2 w (a.1 w m),fun h => ⟨o,?_⟩⟩
  intro w p s z d
  obtain ⟨v,m,b,e⟩ := a.2 w p s z d
  obtain ⟨u,l,c,i⟩ := h v m s z b
  exact ⟨u,l,c,fun x r => i x (by simpa [EqualOn] using e x r)⟩

variable [DecidableEq R]

def calibrate (f : Pattern n → Word → R) (ref pool : List Word) :=
  ref.all fun w => (cube n).all fun s => (cube n).all fun z =>
    decide (f s w≠f z w) == false || pool.any fun v =>
      decide (f s v≠f z v) && (cube n).all fun x => decide (f s w=f x w → f s v=f x v)

theorem localTest :
    calibrate f ref pool=true ↔ ∀ w∈ref, Refines f pool w := by
  simp only [calibrate,List.all_eq_true,List.any_eq_true,Bool.or_eq_true,Bool.and_eq_true,
    beq_iff_eq,decide_eq_false_iff_not,decide_eq_true_eq,HistoryBranchMask.listed,
    forall_const,Refines,Preserves,EqualOn,List.mem_singleton,forall_eq]
  grind

theorem calibrated (a : Complete f ref) (o : LegalList n pool) :
    calibrate f ref pool=true ↔ Complete f pool := by
  rw [localTest,transitive a o]

#print axioms transitive
#print axioms localTest
#print axioms calibrated
end HistoryClassBasis
end Envelope
