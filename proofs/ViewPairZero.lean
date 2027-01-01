import ViewPairRestricted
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
def zeroWord (n : Nat) := HistoryBranchTest.scan (List.finRange n) 1

theorem zeroSafe (n : Nat) : LegalList n [zeroWord n] := by
  intro w m
  obtain rfl := List.mem_singleton.mp m
  exact permitted _ _

theorem rawZero (i : Fin n) (s : Pattern n) :
    HistoryBranchRaw.test s (zeroWord n) ↔ s=HistoryBranchEdge.zero n := by
  have e : List.finRange n≠[] := List.ne_nil_of_mem (List.mem_finRange i)
  rw [zeroWord,HistoryBranchTest.threshold _ e (by decide)]
  constructor
  · intro b
    funext j
    apply Bool.eq_false_iff.mpr
    intro a
    have m : j∈(List.finRange n).filter s := by simp [a]
    have := List.length_pos_of_mem m
    omega
  rintro rfl
  simp [HistoryBranchEdge.zero,sameBit]

theorem cleanZero (s : Pattern n) :
    clean s (extract n (zeroWord n))=true ↔ s=HistoryBranchEdge.zero n := by
  rw [zeros]
  constructor
  · intro a
    funext i
    apply a i
    simp [extract,zeroWord,HistoryBranchTest.contains]
    exact .inl ⟨i,rfl⟩
  rintro rfl _ _
  rfl

theorem distinguishZero (i : Fin n) :
    Joint n [zeroWord n] s=Joint n [zeroWord n] t ↔ (s=HistoryBranchEdge.zero n ↔ t=HistoryBranchEdge.zero n) := by
  rw [← jointRep _ (zeroSafe n)]
  simp only [EqualOn,List.mem_singleton,forall_eq]
  rw [HistoryBranchJoint.pair _ _ (zeroSafe n _ (by simp)),rawZero i,rawZero i,
    Bool.eq_iff_iff,cleanZero,cleanZero,and_self]

theorem forceZero (i : Fin n)
    (b : Reflects xs (Allow false ok (Joint n)) (Joint n)) : HistoryBranchEdge.zero n∈xs := by
  apply Classical.byContradiction
  intro a
  have l : OnSample xs (Joint n []) (Joint n [zeroWord n]) := by
    intro x m y p _
    apply (distinguishZero i).mpr
    exact ⟨fun e => (a (e ▸ m)).elim,fun e => (a (e ▸ p)).elim⟩
  have e := b [] ⟨by simp [LegalList],by simp⟩ _ ⟨zeroSafe n,by simp⟩ l
    (HistoryBranchEdge.zero n) (toggled (HistoryBranchEdge.zero n) i) rfl
  exact flipNe _ i (((distinguishZero i).mp e).mp rfl)

#print axioms zeroSafe
#print axioms rawZero
#print axioms cleanZero
#print axioms distinguishZero
#print axioms forceZero
end HistoryMenuPair
end Envelope
