import ViewAdaptiveChannel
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

variable {rel : Pattern n → Pattern n → Prop}
def sample (rev limited : Bool) (ok : Pattern n → Bool) :=
  if limited then HistoryMenuCatalog.select rev false ok
  else HistoryAllMenus.sample rev false ok

theorem criterion :
    Against E rev limited xs ok (n:=n) bothBits ↔ sample rev limited ok ⊆ xs := by
  cases limited
  · exact full
  exact identifying

theorem rawCriterion :
    Against E rev limited xs ok (n:=n) rawBit ↔ sample rev limited ok ⊆ xs :=
  (same (U:=Unit)).trans criterion

theorem jointChanges :
    Change E limited xs ok (n:=n) bothBits ↔ sample false limited ok ⊆ xs :=
  (changes (U:=Unit) jointFamily).trans criterion

theorem rawChanges :
    Change E limited xs ok (n:=n) rawBit ↔ sample false limited ok ⊆ xs :=
  (changes (U:=Unit) rawFamily).trans rawCriterion

theorem optimal (E U : Type) (rev limited : Bool) (ok : Pattern n → Bool) :
    Against E rev limited (sample rev limited ok) ok bothBits ∧
    Against E rev limited (sample rev limited ok) ok rawBit ∧
    ∀ xs, (Against U rev limited xs ok bothBits ∨ Against U rev limited xs ok rawBit) →
      (sample rev limited ok).length≤xs.length := by
  have h : (sample rev limited ok).Nodup := by
    unfold sample
    split <;> exact (HistoryBranchAugment.once n).filter _
  exact ⟨criterion.mpr (fun _ m => m),rawCriterion.mpr (fun _ m => m),
    fun _ z => h.length_le_of_subset (z.elim criterion.mp rawCriterion.mp)⟩

def packedAdaptive (n : Nat) (rev limited : Bool) (m : Nat) :=
  (sample rev limited (fun x : Pattern n => m.testBit (HistoryGroupPanel.pack x))).map
    HistoryGroupPanel.pack

def examplePaths :=
  (cube 2).map (route bothBits (branch bothBits (HistoryBranchEdge.zero 2) 0))

theorem contrast :
    packedAdaptive 2 false true 12=[0,1,2,3] ∧ catalog false true 12=[2,3] ∧
    packedAdaptive 2 false false 12=[0,1,2,3] ∧ packedSample 2 false true 12=[1,2,3] ∧
    examplePaths=[[[3,5]],[[3,5]],[[3,5],[2,5]],[[3,5],[2,5]]] := by
  decide +kernel

#print axioms criterion
#print axioms rawCriterion
#print axioms jointChanges
#print axioms rawChanges
#print axioms optimal
#print axioms contrast
end HistoryAdaptiveSample
end Envelope
