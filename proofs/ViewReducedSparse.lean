import ViewPairLaw
namespace Envelope
namespace HistoryReducedPair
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

open HistoryBranchSupport
def Free (ok : Pattern n → Bool) (s : Pattern n) (i : Fin n) :=
  ∀ x, ok x=true → ¬HistoryBranchSupport.Dominates s x i

def identify (s : Pattern n) (i : Fin n) : Pattern n :=
  fun j => decide (j=i) || !(s j)

theorem hard (s : Pattern n) (i : Fin n) :
    profile (sparse s i) (toggled s i)=profile (sparse s i) s := by
  apply List.map_inj_left.mpr
  intro g m
  exact Classical.byContradiction fun r =>
    missed s i ⟨g,m,HistoryBranchPool.required r⟩

theorem safe (p : Free ok s i) : Identified ok (profile (sparse s i)) := by
  intro x m y e
  exact Classical.byContradiction fun d => p x m (HistoryBranchSupport.contains e.symm d)

theorem picks (s : Pattern n) (i : Fin n) :
    clean s (identify s i)≠clean (toggled s i) (identify s i) := by
  have a : clean s (identify s i)=true ↔ s i=false := by
    rw [zeros]
    exact ⟨fun h => h i (by simp [identify]),fun b j m => by
      simp [identify] at m
      rcases m with rfl|l
      · exact b
      exact l⟩
  have b : clean (toggled s i) (identify s i)=true ↔ s i=true := by
    rw [zeros]
    constructor
    · intro h
      simpa [toggled] using h i (by simp [identify])
    intro z j m
    by_cases e : j=i
    · simp [toggled,e,z]
    simpa [toggled,e] using (show s j=false by simpa [identify,e] using m)
  intro e
  rw [e,b] at a
  cases l : s i <;> simp [l] at a

theorem context (h : HistoryBranchSupport.Dominates s u i)
    (c : clean u (identify s i)=true) :
    ∀ j, j≠i → u j=s j := by
  intro j d
  cases a : s j
  · exact (zeros _ _).mp c j (by simp [identify,a])
  exact h j d a

#print axioms hard
#print axioms safe
#print axioms picks
#print axioms context
end HistoryReducedPair
end Envelope
