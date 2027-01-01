import ViewPairZero
namespace Envelope
namespace HistoryMenuPair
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
theorem fullJoint :
    EveryPair E xs ok (Allow false ok (Joint n)) (Joint n) ↔
      Contains xs ok ∧ ((∃ x, ok x=true) → Full xs) := by
  have r := rich (limited:=false) (ok:=ok) (jointChannel n) jointRep
  refine ⟨fun h => ?_,fun h => anyFull r h.1 h.2⟩
  obtain ⟨a,b⟩ := (criterion r).mp h
  refine ⟨a,fun z => ?_⟩
  have g : Every E false xs ok (Joint n) :=
    (general (existsMenu (jointChannel n) jointRep ok)).mpr
      ⟨a,fun m _ o => detects r (b m) ⟨o,by simp⟩⟩
  by_cases d : 2≤n
  · intro x
    by_cases l : ∃ i, x i=true
    · exact ((jointWide d).mp g).2 z x l
    have e : x=HistoryBranchEdge.zero n := funext fun i =>
      Bool.eq_false_iff.mpr fun p => l ⟨i,p⟩
    rw [e]
    exact forceZero ⟨0,by omega⟩ (b z)
  exact ((jointSmall (by omega)).mp g).2 z

def basisList (limited jnt : Bool) (ok : Pattern n → Bool) :=
  if limited then HistoryMenuCatalog.select false jnt ok else HistoryAllMenus.sample false false ok

theorem law : Compare E limited jnt xs ok ↔ basisList limited jnt ok ⊆ xs := by
  cases limited
  · change Compare E false jnt xs ok ↔ HistoryAllMenus.sample false false ok ⊆ xs
    rw [← HistoryAllMenus.inclusion (E:=E),HistoryAllMenus.law]
    cases jnt
    · exact fullRaw
    exact fullJoint
  exact restricted

theorem optimal (E U : Type) (limited jnt : Bool) (ok : Pattern n → Bool) :
    Compare E limited jnt (basisList limited jnt ok) ok ∧
    ∀ xs, Compare U limited jnt xs ok → (basisList limited jnt ok).length≤xs.length := by
  have p : (basisList limited jnt ok).Nodup := by
    unfold basisList
    split <;> exact (HistoryBranchAugment.once n).filter _
  exact ⟨law.mpr (fun _ h => h),fun _ h => List.Nodup.length_le_of_subset p (law.mp h)⟩

def packedPair (n : Nat) (limited jnt : Bool) (m : Nat) :=
  (basisList limited jnt (fun x : Pattern n => m.testBit (HistoryGroupPanel.pack x))).map
    HistoryGroupPanel.pack

theorem contrast :
    packedPair 2 true true 12=[2,3] ∧ packedPair 2 false true 12=[0,1,2,3] ∧
    packedSample 2 false true 12=[1,2,3] ∧ packedPair 2 false true 0=[] := by
  decide +kernel

#print axioms fullJoint
#print axioms law
#print axioms optimal
#print axioms contrast
end HistoryMenuPair
end Envelope
