import ViewTripleExample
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
def reveal (x : Pattern 2) (_ : Word) := x
def one : Pattern 2 := HistoryBranchJoint.point 0
def rows := [one,peak 2]
def permitOne (x : Pattern 2) := decide (x=one)

theorem twoRows : one≠peak 2 ∧ one≠HistoryBranchEdge.zero 2 ∧
    peak 2≠HistoryBranchEdge.zero 2 := by decide +kernel

theorem rich :
    ∃ tree, HistoryAdaptiveSample.Legal reveal tree ∧ Coarsens (record reveal tree) id := by
  refine ⟨fixed [[]],?_,?_⟩
  · intro x
    rw [fixedRoute]
    simp [LegalList,Over]
  intro x y e
  rw [HistoryAdaptiveSample.path,fixedRoute] at e
  exact e [] (by simp)

theorem forward : Against E false false rows permitOne reveal := by
  intro t _
  have c : Contains rows permitOne := by simp [ViewProtected.Contains,rows,permitOne]
  apply (covered c).mpr
  intro _ d x y e
  cases t with
  | stop =>
    exact (twoRows.1 (d one (by simp [rows]) (peak 2) (by simp [rows]) rfl)).elim
  | ask w next =>
    exact HistoryAdaptiveSample.path.mp e w (by simp [route,Transcript.trace])

theorem reverse : Against E true false rows permitOne bothBits := by
  apply (HistoryAdaptiveSample.law jointFamily).mpr
  refine ⟨by simp [ViewProtected.Contains,rows,permitOne],?_⟩
  rintro ⟨x,y,m,l,d⟩
  simp only [permitOne,decide_eq_true_eq] at m l
  exact (d (m.trans l.symm)).elim

theorem fail : ¬Cross E false rows permitOne reveal bothBits := by
  intro h
  have a : Allowed false permitOne reveal (.stop ()) := by
    simp [HistoryAdaptiveSample.Allowed,HistoryAdaptiveSample.Legal,route,Transcript.trace,LegalList,Identified,exempt]
  have b : Allowed false permitOne bothBits (fixed [zeroWord 2]) := by
    refine ⟨fun x => ?_,by simp [Identified,exempt]⟩
    rw [fixedRoute]
    exact zeroSafe _
  have e (x y : Pattern 2) :
      record bothBits (fixed [zeroWord 2]) x=record bothBits (fixed [zeroWord 2]) y ↔
        (x=HistoryBranchEdge.zero 2 ↔ y=HistoryBranchEdge.zero 2) := by
    rw [fixedRecord,fixedRecord]
    exact distinguishZero (0 : Fin 2)
  have z (x : Pattern 2) (m : x∈rows) : x≠HistoryBranchEdge.zero 2 := by
    simp [rows] at m
    rcases m with rfl|rfl
    · exact twoRows.2.1
    exact twoRows.2.2
  have g : OnSample rows (record reveal (.stop ())) (record bothBits (fixed [zeroWord 2])) :=
    fun x m y l _ => (e _ _).mpr ⟨fun d => (z x m d).elim,fun d => (z y l d).elim⟩
  have p := (ViewSample.law.mp (h _ a _ b)).2 ⟨one,by simp [permitOne]⟩ (sampleCheck.mpr g)
  exact twoRows.2.1 (((e _ _).mp (p.1 (HistoryBranchEdge.zero 2) one rfl)).mp rfl)

theorem counter (E : Type) :
    Against E false false rows permitOne reveal ∧ Against E true false rows permitOne bothBits ∧
    ¬Cross E false rows permitOne reveal bothBits := ⟨forward,reverse,fail⟩

#print axioms twoRows
#print axioms rich
#print axioms forward
#print axioms reverse
#print axioms fail
#print axioms counter
end HistoryTripleSample
end Envelope
