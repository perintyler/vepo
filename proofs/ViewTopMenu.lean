import ViewAllSelect
namespace Envelope
namespace HistoryTopMenu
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
def peak (n : Nat) : Pattern n := fun _ => true
def dropBit (i : Fin n) := toggled (peak n) i
def Reduced (n : Nat) (ws : List Word) := profile (ws.map (extract n))

theorem represents : Represents answers (Reduced n) :=
  fun _ o _ _ => HistoryBranchHierarchy.equal o

theorem peakTest :
    Coarsens (profile gs) id ↔ Local gs (peak n) := by
  constructor
  · exact fun a i h => flipNe (peak n) i (a _ _ h)
  intro h x y e
  have u : Covers gs x := by
    intro i
    obtain ⟨g,m,l⟩ := HistoryBranchPool.need h i
    exact ⟨g,m,HistoryBranchSupport.weaken (fun _ _ _ => rfl) l⟩
  exact (HistoryBranchPool.sufficient u y e.symm).symm

theorem existsHit (ok : Pattern n → Bool) :
    ∃ ws, LegalList n ws ∧ Identified ok (Reduced n ws) := by
  let l := (List.finRange n).map HistoryBranchJoint.point
  obtain ⟨o,b⟩ := wordList l
  refine ⟨_,o,?_⟩
  rw [Reduced,b]
  intro x _ y e
  apply HistoryBranchPool.sufficient _ _ e.symm
  intro i
  exact ⟨_,List.mem_map.mpr ⟨i,List.mem_finRange _,rfl⟩,by simp [Isolates,HistoryBranchJoint.point]⟩

theorem classify (a : HistoryBranchSupport.Dominates (peak n) s i) :
    s=peak n ∨ s=dropBit i := by
  cases p : s i
  · right
    funext j
    by_cases d : j=i
    · subst j
      simp [dropBit,toggled,peak,p]
    simp [dropBit,toggled,d,a j d rfl,peak]
  left
  funext j
  by_cases d : j=i
  · exact d.symm ▸ p
  exact a j d rfl

#print axioms represents
#print axioms peakTest
#print axioms existsHit
#print axioms classify
end HistoryTopMenu
end Envelope
