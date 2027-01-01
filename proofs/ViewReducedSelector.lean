import ViewReducedFree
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
def dominatesBit (s x : Pattern n) (i : Fin n) :=
  (List.finRange n).all fun j => j==i || !(s j) || x j

def freeBit (ok : Pattern n → Bool) (s : Pattern n) (i : Fin n) :=
  !((cube n).any fun x => ok x && dominatesBit s x i)

theorem dom :
    dominatesBit s t i=true ↔ HistoryBranchSupport.Dominates s t i := by
  simp [dominatesBit,HistoryBranchSupport.Dominates]
  grind

theorem free : freeBit ok s i=true ↔ Free ok s i := by
  rw [freeBit,Bool.not_eq_true',Bool.eq_false_iff,Ne,List.any_eq_true]
  simp only [HistoryBranchMask.listed,Bool.and_eq_true,dom,true_and,Free]
  grind

def select (limited : Bool) (ok : Pattern n → Bool) :=
  (cube n).filter fun s => ok s || (needBit false ok &&
    (List.finRange n).any (freeBit (exempt limited ok) s))

theorem member :
    s∈select limited ok ↔ ok s=true ∨
      (∃ x, ok x=true) ∧ ∃ i, Free (exempt limited ok) s i := by
  simp [select,HistoryBranchMask.listed,needIff,HistoryMenuCatalog.Need,free]

theorem inclusion : Compare E limited xs ok ↔ select limited ok ⊆ xs := by
  rw [law]
  constructor
  · rintro ⟨a,h⟩ x l
    rcases member.mp l with b|⟨m,p⟩
    · exact a x b
    exact h m x p
  exact fun h => ⟨fun _ a => h (member.mpr (.inl a)),
    fun m _ p => h (member.mpr (.inr ⟨m,p⟩))⟩

theorem optimal (E U : Type) (limited : Bool) (ok : Pattern n → Bool) :
    Compare E limited (select limited ok) ok ∧
    ∀ xs, Compare U limited xs ok → (select limited ok).length≤xs.length :=
  ⟨inclusion.mpr (fun _ m => m),fun _ h =>
    List.Nodup.length_le_of_subset ((HistoryBranchAugment.once n).filter _) (inclusion.mp h)⟩

def packedReduced (n : Nat) (limited : Bool) (m : Nat) :=
  (select limited (fun x : Pattern n => m.testBit (HistoryGroupPanel.pack x))).map
    HistoryGroupPanel.pack

theorem contrast :
    packedReduced 3 true 128=[7] ∧ packedReduced 3 true 8=[3,4,5,6,7] ∧
    packedTop 3 false true 8=[3,5,6,7] ∧
    packedReduced 3 false 128=[0,1,2,3,4,5,6,7] ∧ packedReduced 3 true 0=[] := by
  decide +kernel

#print axioms dom
#print axioms free
#print axioms member
#print axioms inclusion
#print axioms optimal
#print axioms contrast
end HistoryReducedPair
end Envelope
