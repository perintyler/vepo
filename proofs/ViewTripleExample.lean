import ViewTripleSelect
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
def extra (enabled : Bool) (x : Pattern 2) (w : Word) :=
  if w=pairWord (0 : Fin 2) then x 0
  else if w=pairWord (1 : Fin 2) then x 1
  else enabled && (x 0 != x 1)

def probes : List Word := [[2,5],[3,5],[]]

theorem safe : LegalList 2 probes := by
  intro w m
  simp only [probes,List.mem_cons,List.not_mem_nil,or_false] at m
  rcases m with rfl|rfl|rfl
  · exact allowedPair (0 : Fin 2)
  · exact allowedPair (1 : Fin 2)
  simp [Over]

theorem reads (e : Bool) : Reads (extra e) := by
  intro s t i
  have z : i=0 ∨ i=1 := by omega
  rcases z with rfl|rfl <;> simp [extra,pairWord]

theorem basis (e : Bool) : Basis (extra e) probes := by
  refine ⟨safe,?_⟩
  rintro s t x _ ⟨w,_,p⟩
  by_cases a : w=pairWord (0 : Fin 2)
  · exact ⟨w,by simp [a,probes,pairWord],p⟩
  by_cases b : w=pairWord (1 : Fin 2)
  · exact ⟨w,by simp [b,probes,pairWord],p⟩
  exact ⟨[],by simp [probes],by simp [Split,extra,a,b] at p;simpa [Split,extra,pairWord] using p⟩

def packed (e : Bool) (m : Nat) :=
  (choose false true (fun x => m.testBit (HistoryGroupPanel.pack x)) (extra e) probes).map
    HistoryGroupPanel.pack

theorem contrast :
    packed false 6=[1,2] ∧ packed true 6=[0,1,2,3] ∧
    check (extra true) probes (HistoryBranchEdge.zero 2) (peak 2)=true ∧
    check (extra false) probes (HistoryBranchEdge.zero 2) (peak 2)=false := by
  decide +kernel

#print axioms safe
#print axioms reads
#print axioms basis
#print axioms contrast
end HistoryTripleSample
end Envelope
