import ViewTopLaw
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
theorem fromRaw (h : Valid E rev false xs ok) :
    Test U rev true xs ok := by
  obtain ⟨a,b⟩ := HistoryMenuCatalog.law.mp h
  apply identifying.mpr
  exact ⟨a,fun m i u v => b m _ _ u v ⟨.inl ⟨i,rfl⟩,by simp⟩⟩

theorem fromJoint (h : HistoryAllMenus.Validate E rev true xs ok) :
    Test U rev false xs ok := by
  obtain ⟨a,b⟩ := HistoryAllMenus.law.mp h
  apply law.mpr
  refine ⟨a,fun m i _ _ => ?_⟩
  have z := b m
  by_cases d : 2≤n
  · obtain ⟨j,q⟩ := HistoryAllMenus.other d i
    have p : Positive xs := by simpa [Core,d] using z
    exact ⟨p _ ⟨i,rfl⟩,p _ ⟨j,by simp [dropBit,toggled,q,peak]⟩⟩
  have p : Full xs := by simpa [Core,d] using z
  exact ⟨p _,p _⟩

theorem withPeak (m : ok (peak n)=true) :
    Test E rev true xs ok ↔ Contains xs ok := by
  change ValidMenus E rev xs ok (Reduced n) ↔ _
  rw [identifying]
  exact ⟨And.left,fun h => ⟨h,fun _ _ u => by simp [m] at u⟩⟩

def packedTop (n : Nat) (rev limited : Bool) (m : Nat) :=
  (choose rev limited (fun x : Pattern n => m.testBit (HistoryGroupPanel.pack x))).map
    HistoryGroupPanel.pack

theorem contrast :
    packedTop 3 false false 128=[3,5,6,7] ∧ packedTop 3 false true 128=[7] ∧
    packedTop 3 false true 1=[0,3,5,6,7] ∧ packedTop 3 true false 1=[0] ∧
    packedSample 3 false true 128=[1,2,3,4,5,6,7] ∧
    packedSample 3 false false 128=[0,1,2,3,4,5,6,7] := by
  decide +kernel

#print axioms fromRaw
#print axioms fromJoint
#print axioms withPeak
#print axioms contrast
end HistoryTopMenu
end Envelope
