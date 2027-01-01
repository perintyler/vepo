import ViewBasisCheck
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
theorem triples (a : Complete f pool) : HistoryTripleSample.Basis f pool := by
  refine ⟨a.1,?_⟩
  rintro s t z _ ⟨w,o,e,d⟩
  obtain ⟨v,m,b,h⟩ := a.2 w o s z d
  exact ⟨v,m,h t (by simpa [EqualOn] using e),b⟩

theorem copy (o : LegalList n pool)
    (a : ∀ w, Over (HistoryBranchClass.allowed n) w → ∃ v∈pool, ∀ s, f s w=f s v) :
    Complete f pool := by
  refine ⟨o,fun w p s z d => ?_⟩
  obtain ⟨v,m,h⟩ := a w p
  exact ⟨v,m,fun e => d ((h s).trans (e.trans (h z).symm)),
    fun x b => (h s).symm.trans ((b w (by simp)).trans (h x))⟩

def detailed (s : Pattern 2) (w : Word) :=
  if w=[2,5] then (s 0,false)
  else if w=[3,5] then (false,s 1)
  else (s 0,s 1)

theorem full : Complete detailed probes := by
  apply copy HistoryTripleSample.safe
  intro w _
  by_cases a : w=[2,5] ∨ w=[3,5]
  · exact ⟨w,by simp [probes];grind,fun _ => rfl⟩
  simp only [not_or] at a
  exact ⟨[],by simp [probes],fun _ => by simp [detailed,a]⟩

theorem smaller : Complete detailed HistoryCapture.coords :=
  (calibrated full HistoryCapture.legal).mp (by decide +kernel)

theorem omitted : ∀ w∈HistoryCapture.coords,
    ¬HistoryAdaptiveStatic.Same (fun s => detailed s w) (fun s => detailed s []) := by
  simp only [HistoryCapture.coords,List.mem_cons,List.not_mem_nil,or_false]
  rintro w (rfl|rfl) a
  · exact (show detailed (HistoryBranchEdge.zero 2) []≠
      detailed (HistoryBranchJoint.point (1 : Fin 2)) [] by decide +kernel)
      ((a _ _).mp (by decide +kernel))
  exact (show detailed (HistoryBranchEdge.zero 2) []≠
    detailed (HistoryBranchJoint.point (0 : Fin 2)) [] by decide +kernel)
    ((a _ _).mp (by decide +kernel))

theorem insufficient :
    Captures HistoryCapture.singleton HistoryCapture.coords ∧
    ¬Complete HistoryCapture.singleton HistoryCapture.coords :=
  ⟨HistoryCapture.captures,fun a => HistoryCapture.strict (triples a)⟩

#print axioms triples
#print axioms copy
#print axioms full
#print axioms smaller
#print axioms omitted
#print axioms insufficient
end HistoryClassBasis
end Envelope
