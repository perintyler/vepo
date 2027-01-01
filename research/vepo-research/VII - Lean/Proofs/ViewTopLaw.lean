import ViewTopSole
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
variable {limited : Bool}

def Test (E : Type) (rev limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool) :=
  if limited then ValidMenus E rev xs ok (Reduced n) else Every E rev xs ok (Reduced n)

def exempt (limited : Bool) (ok : Pattern n → Bool) (s : Pattern n) := limited && ok s

theorem identifying :
    ValidMenus E rev xs ok (Reduced n) ↔ Contains xs ok ∧ (Need rev ok → Edges xs ok) := by
  obtain ⟨ws,o,i⟩ := existsHit ok
  constructor
  · intro h
    have z := h ws o i
    have a : Contains xs ok := by
      cases rev
      · exact ((ViewProtected.forward i).mp z).1
      exact ((ViewProtected.reverse i).mp z).1
    exact ⟨a,fun m => restricted.mp (fun w l p => (covered a).mp (h w l p) m)⟩
  exact fun h w l p => (covered h.1).mpr (fun m => restricted.mpr (h.2 m) w l p)

theorem law :
    Test E rev limited xs ok ↔
      Contains xs ok ∧ (Need rev ok → Edges xs (exempt limited ok)) := by
  cases limited
  · change Every E rev xs ok (Reduced n) ↔ _
    rw [general (existsHit ok),unrestricted]
    rfl
  exact identifying

def choose (rev limited : Bool) (ok : Pattern n → Bool) :=
  (cube n).filter fun x => ok x || (needBit rev ok && (List.finRange n).any fun i =>
    !(exempt limited ok (peak n)) && !(exempt limited ok (dropBit i)) &&
    (decide (x=peak n) || decide (x=dropBit i)))

theorem member :
    s∈choose rev limited ok ↔ ok s=true ∨
    (Need rev ok ∧ ∃ i, (exempt limited ok (peak n)=false ∧
      exempt limited ok (dropBit i)=false) ∧ (s=peak n ∨ s=dropBit i)) := by
  simp [choose,HistoryBranchMask.listed,needIff]

theorem inclusion : Test E rev limited xs ok ↔ choose rev limited ok ⊆ xs := by
  rw [law]
  constructor
  · rintro ⟨a,h⟩ x l
    rcases member.mp l with b|⟨m,i,⟨u,v⟩,rfl|rfl⟩
    · exact a x b
    · exact (h m i u v).1
    exact (h m i u v).2
  intro h
  refine ⟨fun x a => h (member.mpr (.inl a)),?_⟩
  intro z i u v
  exact ⟨h (member.mpr (.inr ⟨z,i,⟨u,v⟩,.inl rfl⟩)),
    h (member.mpr (.inr ⟨z,i,⟨u,v⟩,.inr rfl⟩))⟩

theorem optimal (E U : Type) (rev limited : Bool) (ok : Pattern n → Bool) :
    Test E rev limited (choose rev limited ok) ok ∧
    ∀ xs, Test U rev limited xs ok → (choose rev limited ok).length≤xs.length :=
  ⟨inclusion.mpr (fun _ m => m),fun _ h =>
    List.Nodup.length_le_of_subset ((HistoryBranchAugment.once n).filter _) (inclusion.mp h)⟩

#print axioms identifying
#print axioms law
#print axioms member
#print axioms inclusion
#print axioms optimal
end HistoryTopMenu
end Envelope
