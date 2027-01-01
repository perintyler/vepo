import ViewCanonicalTest
namespace Envelope
namespace HistoryCanonical
open HistoryJointBasis
open HistoryPrincipal
open HistoryMaximal
open HistoryFiniteComparison
open HistoryClassBasis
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

variable {table : Pattern n → Option (Pattern n)}

variable {top : Script R}

variable {obs : Pattern n → Word → Bool}

variable {b' : Bool} {v' : Word}
def trim (obs : Pattern n → Word → Bool) : List Word → List Word
  | [] => []
  | w::ws =>
    let t := trim obs ws
    if row obs w∈t.map (row obs) then t else w::t

theorem properties (obs : Pattern n → Word → Bool) (ws : List Word) :
    trim obs ws ⊆ ws ∧ ((trim obs ws).map (row obs)).Nodup ∧
      ws.map (row obs) ⊆ (trim obs ws).map (row obs) := by
  induction ws with
  | nil => simp [trim]
  | cons w ws ih =>
    obtain ⟨p,d,h⟩ := ih
    simp only [trim,List.map_cons]
    split
    next m =>
      exact ⟨fun _ a => List.mem_cons_of_mem _ (p a),d,List.cons_subset.mpr ⟨m,h⟩⟩
    next m =>
      rw [List.map_cons]
      exact ⟨List.cons_subset_cons _ p,List.nodup_cons.mpr ⟨m,d⟩,List.cons_subset_cons _ h⟩

def shortest (obs : Pattern n → Word → Bool) (ref : List Word) :=
  trim obs (ref.filter (needed obs))

theorem optimal (s : Standard obs ref) :
    HistoryClassBasis.Complete obs (shortest obs ref) ∧
    ∀ pool, HistoryClassBasis.Complete obs pool → (shortest obs ref).length≤pool.length := by
  obtain ⟨p,d,h⟩ := properties obs (ref.filter (needed obs))
  have o : LegalList n (shortest obs ref) := fun w m => s.1.1 w (List.mem_filter.mp (p m)).1
  refine ⟨(characterization s o).mpr h,fun pool a => ?_⟩
  have l := d.length_le_of_subset
    (List.Subset.trans (List.map_subset (row obs) p) ((characterization s a.1).mp a))
  simpa [shortest] using l

def rawList (n : Nat) := shortest (n:=n) rawBit (rawPool n)
def redList (n : Nat) := shortest (n:=n) reducedBit (reducedPool n)

theorem rawMin (n : Nat) :
    HistoryClassBasis.Complete (n:=n) rawBit (rawList n) ∧
    ∀ pool, HistoryClassBasis.Complete (n:=n) rawBit pool → (rawList n).length≤pool.length :=
  optimal (rawStandard n)

theorem redMin (n : Nat) :
    HistoryClassBasis.Complete (n:=n) reducedBit (redList n) ∧
    ∀ pool, HistoryClassBasis.Complete (n:=n) reducedBit pool → (redList n).length≤pool.length :=
  optimal (redStandard n)

#print axioms properties
#print axioms optimal
#print axioms rawMin
#print axioms redMin
end HistoryCanonical
end Envelope
