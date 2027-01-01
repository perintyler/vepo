import ViewTripleWeak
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
def outside (s t u : Pattern n) := decide (u≠s ∧ u≠t)

variable [DecidableEq R]

theorem cannot : HistoryTripleSample.check f ws s s=false :=
  Bool.eq_false_iff.mpr fun e => (HistoryTripleSample.checked.mp e).1 rfl

theorem symmetric (a : HistoryTripleSample.check f ws s t=true) :
    HistoryTripleSample.check f ws t s=true := by
  obtain ⟨d,h⟩ := HistoryTripleSample.checked.mp a
  refine HistoryTripleSample.checked.mpr ⟨Ne.symm d,?_⟩
  intro x l p
  obtain ⟨w,m,e,z⟩ := h x p l
  exact ⟨w,m,e.symm,fun b => z (e.trans b)⟩

theorem recover
    (m : s∈HistoryTripleSample.choose false true (outside s t) f ws) :
    HistoryTripleSample.check f ws s t=true := by
  have a := (List.mem_filter.mp m).2
  rw [HistoryTripleSample.needed,Bool.or_eq_true] at a
  rcases a with h|h
  · simp [outside] at h
  obtain ⟨_,u,_,l⟩ := And.intro (Bool.and_eq_true_iff.mp h).1
    (List.any_eq_true.mp (Bool.and_eq_true_iff.mp h).2)
  obtain ⟨h,p⟩ := Bool.and_eq_true_iff.mp l
  have b : HistoryTripleSample.check f ws s u=true :=
    (Bool.or_eq_true_iff.mp p).elim id symmetric
  have z := (HistoryTripleSample.checked.mp b).1
  by_cases d : u=t
  · exact d ▸ b
  have : exempt true (outside s t) u=true := by simp [exempt,outside,d,Ne.symm z]
  simp [this] at h

def Pass (E : Type) (f : Pattern n → Word → R) (ws : List Word) (ok : Pattern n → Bool) :=
  Against E false true (HistoryTripleSample.choose false true ok f ws) ok f

theorem necessary (r : Reads f) (o : LegalList n ws)
    (h : ∀ s t, s≠t → Pass E f ws (outside s t)) : Captures f ws := by
  refine ⟨o,fun s t p u a b => ?_⟩
  have z : HistoryMenuCatalog.Need false (outside s t) :=
    ⟨u,by simp [outside,a,b]⟩
  have m := ((HistoryAdaptiveFiber.law r).mp (h s t p.1)).2 z s t
    (by simp [exempt,outside]) (by simp [exempt,outside]) p
  exact (HistoryTripleSample.checked.mp (recover m.1)).2 u a b

#print axioms cannot
#print axioms symmetric
#print axioms recover
#print axioms necessary
end HistoryCapture
end Envelope
