import ViewAdaptiveReduced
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
def choose (rev limited : Bool) (ok : Pattern n → Bool) :=
  (cube n).filter fun x => ok x || (needBit rev ok && !(exempt limited ok x) &&
    (List.finRange n).any fun i => !(exempt limited ok (toggled x i)))

theorem member :
    s∈choose rev limited ok ↔ ok s=true ∨
      ((Need rev ok ∧ exempt limited ok s=false) ∧ ∃ i, exempt limited ok (toggled s i)=false) := by
  simp [choose,HistoryBranchMask.listed,needIff]

theorem back (s : Pattern n) (i : Fin n) : toggled (toggled s i) i=s := by
  funext j
  by_cases h : j=i <;> simp [toggled,h]

theorem criterion :
    Against E rev limited xs ok (n:=n) reducedBit ↔ choose rev limited ok ⊆ xs := by
  rw [HistoryAdaptiveSample.law family]
  constructor
  · rintro ⟨a,b⟩ x l
    rcases member.mp l with m|⟨⟨z,u⟩,i,v⟩
    · exact a x m
    exact (b z x _ u v ⟨i,rfl⟩).1
  intro h
  refine ⟨fun x m => h (member.mpr (.inl m)),?_⟩
  rintro z x _ u v ⟨i,rfl⟩
  exact ⟨h (member.mpr (.inr ⟨⟨z,u⟩,i,v⟩)),
    h (member.mpr (.inr ⟨⟨z,v⟩,i,by rw [back];exact u⟩))⟩

theorem changes :
    Change E limited xs ok (n:=n) reducedBit ↔ choose false limited ok ⊆ xs :=
  (HistoryAdaptiveSample.changes (U:=Unit) family).trans criterion

theorem optimal (E U : Type) (rev limited : Bool) (ok : Pattern n → Bool) :
    Against E rev limited (choose rev limited ok) ok reducedBit ∧
    ∀ xs, Against U rev limited xs ok reducedBit → (choose rev limited ok).length≤xs.length :=
  ⟨criterion.mpr (fun _ m => m),fun _ h =>
    List.Nodup.length_le_of_subset ((HistoryBranchAugment.once n).filter _) (criterion.mp h)⟩

def packed (n : Nat) (rev limited : Bool) (m : Nat) :=
  (choose rev limited (fun x : Pattern n => m.testBit (HistoryGroupPanel.pack x))).map
    HistoryGroupPanel.pack

theorem contrast :
    packed 2 false true 9=[0,3] ∧ packedAdaptive 2 false true 9=[0,1,2,3] ∧
    packed 3 false true 128=[0,1,2,3,4,5,6,7] ∧
    HistoryReducedPair.packedReduced 3 true 128=[7] ∧
    packed 3 true true 128=[7] := by
  decide +kernel

#print axioms member
#print axioms back
#print axioms criterion
#print axioms changes
#print axioms optimal
#print axioms contrast
end HistoryAdaptiveReduced
end Envelope
