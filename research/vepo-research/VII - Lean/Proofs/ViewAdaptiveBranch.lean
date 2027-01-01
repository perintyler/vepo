import ViewAdaptiveRead
namespace Envelope
namespace HistoryAdaptiveSample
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
def Reads (f : Pattern n → Word → R) :=
  ∀ s t i, f s (pairWord i)=f t (pairWord i) ↔ s i=t i

def IsolatesPair (f : Pattern n → Word → R) (s t : Pattern n) :=
  ∃ tree, Legal f tree ∧ ∀ x y, record f tree x=record f tree y ↔ x=y ∨ Ends s t x y

def branch [DecidableEq R] (f : Pattern n → Word → R) (s : Pattern n) (i : Fin n) :
    Script R :=
  collect (skipBit i) fun rs =>
    if rs=(skipBit i).map (f s) then .stop () else fixed [pairWord i]

theorem skip (r : Reads f) :
    EqualOn f u v (skipBit i) ↔ ∀ j, j≠i → u j=v j := by
  constructor
  · intro e j d
    exact (r u v j).mp (e _ (List.mem_map.mpr ⟨j,by simp [HistoryBranchEdge.others,d],rfl⟩))
  intro h w p
  obtain ⟨j,b,rfl⟩ := List.mem_map.mp p
  exact (r u v j).mpr (h j (by simpa [HistoryBranchEdge.others] using b))

variable [DecidableEq R]

theorem routes (f : Pattern n → Word → R) (s u : Pattern n) (i : Fin n) :
    route f (branch f s i) u=skipBit i ++
      (if (skipBit i).map (f u)=(skipBit i).map (f s) then [] else [pairWord i]) := by
  rw [branch,collectRoute]
  split
  · rfl
  rw [fixedRoute]

theorem branchSafe (f : Pattern n → Word → R) (s : Pattern n) (i : Fin n) :
    Legal f (branch f s i) := by
  intro u w m
  rw [routes] at m
  rcases List.mem_append.mp m with l|l
  · exact omitSafe i _ l
  split at l
  · contradiction
  obtain rfl := List.mem_singleton.mp l
  exact allowedPair i

theorem branchBound (f : Pattern n → Word → R) (s u : Pattern n) (i : Fin n) :
    (route f (branch f s i) u).length≤n := by
  have d : (i :: HistoryBranchEdge.others i).Nodup :=
    List.nodup_cons.mpr ⟨by simp [HistoryBranchEdge.others],(List.nodup_finRange n).filter _⟩
  have a := d.length_le_of_subset (show (i :: HistoryBranchEdge.others i) ⊆ List.finRange n
    from fun _ _ => List.mem_finRange _)
  rw [List.length_finRange,List.length_cons,HistoryBranchEdge.others] at a
  rw [routes,List.length_append,skipBit,List.length_map,HistoryBranchEdge.others]
  split <;> simp only [List.length_nil,List.length_cons] <;> omega

#print axioms skip
#print axioms routes
#print axioms branchSafe
#print axioms branchBound
end HistoryAdaptiveSample
end Envelope
