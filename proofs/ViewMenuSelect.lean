import ViewMenuLaw
namespace Envelope
namespace HistoryMenuCatalog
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

def pairBit (jnt : Bool) (s t : Pattern n) :=
  ((List.finRange n).any (change s t) || swapBit s t) &&
    (!jnt || swapBit s t || together s t)

def needBit (rev : Bool) (ok : Pattern n → Bool) :=
  (cube n).any fun x => ok x && (!rev || (cube n).any fun y => ok y && decide (x≠y))

theorem pairIff : pairBit jnt s t=true ↔ Pair jnt s t := by
  cases jnt <;> simp [pairBit,Pair,Required,HistoryBranchMask.Above,swapLaw,togetherLaw,changeLaw]

theorem needIff : needBit rev ok=true ↔ Need rev ok := by
  cases rev
  · simp [needBit,Need,HistoryBranchMask.listed]
  simp [needBit,Need,HistoryBranchMask.listed,Multiple]

def select (rev jnt : Bool) (ok : Pattern n → Bool) :=
  (cube n).filter fun x => ok x || (needBit rev ok &&
    (cube n).any fun y => !(ok y) && (pairBit jnt x y || pairBit jnt y x))

theorem member :
    s∈select rev jnt ok ↔ ok s=true ∨
      Need rev ok ∧ ∃ t, ok t=false ∧ (Pair jnt s t ∨ Pair jnt t s) := by
  simp [select,HistoryBranchMask.listed,needIff,pairIff]

theorem inclusion : Valid E rev jnt xs ok ↔ select rev jnt ok ⊆ xs := by
  rw [law]
  constructor
  · rintro ⟨h,l⟩ x m
    cases u : ok x
    · rcases member.mp m with e|⟨z,t,v,r|r⟩
      · exact h x e
      · exact (l z x t u v r).1
      exact (l z t x v u r).2
    exact h x u
  intro h
  refine ⟨fun x m => h (member.mpr (.inl m)),?_⟩
  intro z s t u v r
  exact ⟨h (member.mpr (.inr ⟨z,t,v,.inl r⟩)),h (member.mpr (.inr ⟨z,s,u,.inr r⟩))⟩

theorem optimal (E U : Type) (rev jnt : Bool) (ok : Pattern n → Bool) :
    Valid E rev jnt (select rev jnt ok) ok ∧
    ∀ xs, Valid U rev jnt xs ok → (select rev jnt ok).length≤xs.length := by
  exact ⟨inclusion.mpr (fun _ m => m),fun _ h =>
    List.Nodup.length_le_of_subset ((HistoryBranchAugment.once n).filter _) (inclusion.mp h)⟩

#print axioms pairIff
#print axioms needIff
#print axioms member
#print axioms inclusion
#print axioms optimal
end HistoryMenuCatalog
end Envelope
