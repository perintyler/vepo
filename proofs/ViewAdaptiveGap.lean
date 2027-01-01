import ViewAdaptiveMinimum
namespace Envelope
namespace HistoryAdaptiveReduced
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
def permitPeak (n : Nat) (s : Pattern n) := decide (s=peak n)

theorem only : Contains xs (permitPeak n) ↔ peak n∈xs := by
  simp [ViewProtected.Contains,permitPeak]

theorem fixed :
    HistoryReducedPair.Compare E true xs (permitPeak n) ↔ peak n∈xs := by
  rw [HistoryReducedPair.law,only]
  refine ⟨And.left,fun h => ⟨h,?_⟩⟩
  rintro _ s ⟨i,b⟩
  exact (b (peak n) (by simp [exempt,permitPeak]) (fun _ _ _ => rfl)).elim

theorem adaptive (h : 2≤n) :
    Change E true xs (permitPeak n) reducedBit ↔ Full xs := by
  rw [HistoryAdaptiveSample.changes (U:=Unit) family,HistoryAdaptiveSample.law family,only]
  constructor
  · rintro ⟨m,g⟩ x
    by_cases a : x=peak n
    · exact a.symm ▸ m
    have v : ∃ i, x i=false := by
      apply Classical.byContradiction
      intro z
      apply a
      funext i
      cases b : x i
      · exact (z ⟨i,b⟩).elim
      rfl
    obtain ⟨i,p⟩ := v
    obtain ⟨j,d⟩ := other h i
    have l : toggled x j≠peak n := by
      intro e
      have := congrFun e i
      simp [toggled,Ne.symm d,p,HistoryTopMenu.peak] at this
    exact (g ⟨peak n,by simp [permitPeak]⟩ x (toggled x j)
      (by simp [exempt,permitPeak,a]) (by simp [exempt,permitPeak,l]) ⟨j,rfl⟩).1
  exact fun a => ⟨a _,fun _ x y _ _ _ => ⟨a x,a y⟩⟩

theorem gap (E : Type) (h : 2≤n) :
    HistoryReducedPair.Compare E true [peak n] (permitPeak n) ∧
    (∀ l, HistoryReducedPair.Compare E true l (permitPeak n) → 1≤l.length) ∧
    Change E true (cube n) (permitPeak n) reducedBit ∧
    (cube n).length=2^n ∧
    ∀ l, Change E true l (permitPeak n) reducedBit → 2^n≤l.length := by
  have c : (cube n).length=2^n := by simp [cube]
  refine ⟨fixed.mpr (by simp),fun l p => List.length_pos_of_mem (fixed.mp p),
    (adaptive h).mpr HistoryBranchMask.listed,c,?_⟩
  intro l p
  rw [← c]
  exact List.Nodup.length_le_of_subset (HistoryBranchAugment.once n)
    (fun x _ => (adaptive h).mp p x)

#print axioms only
#print axioms fixed
#print axioms adaptive
#print axioms gap
end HistoryAdaptiveReduced
end Envelope
