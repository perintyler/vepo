import ViewAllWidth
namespace Envelope
namespace HistoryAllMenus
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

variable {jnt : Bool}

def sample (rev jnt : Bool) (ok : Pattern n → Bool) :=
  (cube n).filter fun x => ok x || (needBit rev ok &&
    (!(jnt && decide (2≤n)) || (List.finRange n).any x))

theorem inclusion :
    Validate E rev jnt xs ok ↔ sample rev jnt ok ⊆ xs := by
  rw [law]
  have m (x : Pattern n) : x∈sample rev jnt ok ↔ ok x=true ∨
      (Need rev ok ∧ ((jnt && decide (2≤n))=false ∨ ∃ i, x i=true)) := by
    cases jnt <;> simp [sample,HistoryBranchMask.listed,needIff]
  constructor
  · rintro ⟨a,h⟩ x l
    rcases (m x).mp l with b|⟨z,v⟩
    · exact a x b
    have c := h z
    unfold Core at c
    split at c
    · next u => exact c x (v.resolve_left (by simp [u]))
    exact c x
  intro h
  refine ⟨fun x a => h ((m x).mpr (.inl a)),?_⟩
  intro z
  unfold Core
  split
  · exact fun x q => h ((m x).mpr (.inr ⟨z,.inr q⟩))
  next a => exact fun x => h ((m x).mpr (.inr ⟨z,.inl (Bool.eq_false_iff.mpr a)⟩))

theorem optimal (E U : Type) (rev jnt : Bool) (ok : Pattern n → Bool) :
    Validate E rev jnt (sample rev jnt ok) ok ∧
    ∀ xs, Validate U rev jnt xs ok → (sample rev jnt ok).length≤xs.length :=
  ⟨inclusion.mpr (fun _ m => m),fun _ h =>
    List.Nodup.length_le_of_subset ((HistoryBranchAugment.once n).filter _) (inclusion.mp h)⟩

theorem simultaneous :
    (∀ rev jnt, Validate E rev jnt xs ok) ↔ sample false false ok ⊆ xs := by
  constructor
  · exact fun h => inclusion.mp (h false false)
  intro h rev jnt
  obtain ⟨a,b⟩ := law.mp ((inclusion (E:=E) (rev:=false) (jnt:=false)).mpr h)
  apply law.mpr
  refine ⟨a,fun m => ?_⟩
  have c : Full xs := b (HistoryMenuCatalog.active m)
  unfold Core
  split
  · exact fun x _ => c x
  exact c

def packedSample (n : Nat) (rev jnt : Bool) (m : Nat) :=
  (sample rev jnt (fun x : Pattern n => m.testBit (HistoryGroupPanel.pack x))).map
    HistoryGroupPanel.pack

theorem contrast :
    packedSample 2 false false 12=[0,1,2,3] ∧ packedSample 2 false true 12=[1,2,3] ∧
    catalog false true 12=[2,3] ∧ packedSample 1 false true 2=[0,1] ∧
    packedSample 2 true true 2=[1] ∧ packedSample 0 false false 1=[0] := by
  decide +kernel

#print axioms inclusion
#print axioms optimal
#print axioms simultaneous
#print axioms contrast
end HistoryAllMenus
end Envelope
