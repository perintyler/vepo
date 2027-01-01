import ViewCaptureLaw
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
def singleton (x : Pattern 2) (w : Word) :=
  if w=pairWord (0 : Fin 2) then x 0
  else if w=pairWord (1 : Fin 2) then x 1
  else decide (x=HistoryBranchEdge.zero 2)

def coords : List Word := [[2,5],[3,5]]

theorem legal : LegalList 2 coords := by
  intro w m
  exact HistoryTripleSample.safe w (by simp [coords] at m;simp [probes];grind)

theorem reads : Reads singleton := by
  intro s t i
  have z : i=0 ∨ i=1 := by omega
  rcases z with rfl|rfl <;> simp [singleton,pairWord]

theorem basis : HistoryTripleSample.Basis singleton probes := by
  refine ⟨HistoryTripleSample.safe,?_⟩
  rintro s t x _ ⟨w,_,p⟩
  by_cases a : w=pairWord (0 : Fin 2)
  · exact ⟨w,by simp [a,probes,pairWord],p⟩
  by_cases b : w=pairWord (1 : Fin 2)
  · exact ⟨w,by simp [b,probes,pairWord],p⟩
  exact ⟨[],by simp [probes],by
    simp [HistoryTripleSample.Split,singleton,a,b] at p
    simpa [HistoryTripleSample.Split,singleton,pairWord] using p⟩

theorem captures : Captures singleton coords :=
  (calibrated (HistoryTripleSample.weaken basis) legal).mp (by decide +kernel)

theorem strict : ¬HistoryTripleSample.Basis singleton coords := by
  intro h
  let s := HistoryBranchJoint.point (0 : Fin 2)
  let t := HistoryBranchJoint.point (1 : Fin 2)
  let u := HistoryBranchEdge.zero 2
  have a : s≠t := by decide +kernel
  have b : HistoryTripleSample.Split singleton s t u [] := by
    unfold HistoryTripleSample.Split
    decide +kernel
  obtain ⟨w,m,l⟩ := h.2 s t u a ⟨[],by simp [Over],b⟩
  have z : ∀ w∈coords, ¬HistoryTripleSample.Split singleton s t u w := by
    simp only [coords,List.mem_cons,List.not_mem_nil,or_false]
    rintro w (rfl|rfl) <;> unfold HistoryTripleSample.Split <;> decide +kernel
  exact z w m l

theorem contrast :
    compare singleton probes coords=true ∧ compare (extra true) probes coords=false ∧
    compare (extra true) coords coords=true ∧ compare singleton probes [[2,5]]=false := by
  decide +kernel

#print axioms legal
#print axioms reads
#print axioms basis
#print axioms captures
#print axioms strict
#print axioms contrast
end HistoryCapture
end Envelope
