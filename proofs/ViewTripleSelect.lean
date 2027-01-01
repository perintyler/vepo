import ViewTripleCheck
namespace Envelope
namespace HistoryTripleSample
open HistoryAdaptiveFiber
open HistoryAdaptiveReduced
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
variable [DecidableEq R] [DecidableEq J]

def needed (rev limited : Bool) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) (ws : List Word) (x : Pattern n) :=
  ok x || (needBit rev ok && !(exempt limited ok x) && (cube n).any fun y =>
    !(exempt limited ok y) && (check f ws x y || check f ws y x))

def choose (rev limited : Bool) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) (ws : List Word) :=
  (cube n).filter (needed rev limited ok f ws)

theorem member (a : Captures f ws) :
    s∈choose rev limited ok f ws ↔ ok s=true ∨
      (Need rev ok ∧ exempt limited ok s=false) ∧ ∃ t, exempt limited ok t=false ∧
        (Two f s t ∨ Two f t s) := by
  have e := (agreement a.1).mp a
  simp [choose,needed,HistoryBranchMask.listed,needIff,e]

theorem criterion (r : Reads f) (a : Captures f ws) :
    Against E rev limited xs ok f ↔ choose rev limited ok f ws ⊆ xs := by
  rw [HistoryAdaptiveFiber.law r]
  constructor
  · rintro ⟨c,h⟩ x m
    rcases (member a).mp m with l|⟨⟨z,u⟩,y,v,p|p⟩
    · exact c x l
    · exact (h z x y u v p).1
    exact (h z y x v u p).2
  intro h
  refine ⟨fun x m => h ((member a).mpr (.inl m)),?_⟩
  intro z x y u v p
  exact ⟨h ((member a).mpr (.inr ⟨⟨z,u⟩,y,v,.inl p⟩)),
    h ((member a).mpr (.inr ⟨⟨z,v⟩,x,u,.inr p⟩))⟩

def jointList (limited : Bool) (ok : Pattern n → Bool) (f : Pattern n → Word → R)
    (ws : List Word) (g : Pattern n → Word → J) (us : List Word) :=
  (cube n).filter fun x => needed false limited ok f ws x || needed true limited ok g us x

theorem direction (r : Reads f) (a : Captures f ws) (v : Reads g') (b : Captures g' vs') :
    Cross E limited xs ok f g' ↔ jointList limited ok f ws g' vs' ⊆ xs := by
  rw [HistoryAdaptiveFiber.direction r v,criterion r a,criterion v b]
  constructor
  · rintro ⟨h,k⟩ x m
    obtain ⟨p,l⟩ := List.mem_filter.mp m
    rcases Bool.or_eq_true_iff.mp l with e|e
    · exact h (List.mem_filter.mpr ⟨p,e⟩)
    exact k (List.mem_filter.mpr ⟨p,e⟩)
  intro h
  constructor
  · intro x m
    obtain ⟨p,l⟩ := List.mem_filter.mp m
    exact h (List.mem_filter.mpr ⟨p,Bool.or_eq_true_iff.mpr (.inl l)⟩)
  intro x m
  obtain ⟨p,l⟩ := List.mem_filter.mp m
  exact h (List.mem_filter.mpr ⟨p,Bool.or_eq_true_iff.mpr (.inr l)⟩)

theorem optimal (E U : Type) (r : Reads f) (a : Captures f ws)
    (v : Reads g') (b : Captures g' vs') (limited : Bool) (ok : Pattern n → Bool) :
    Cross E limited (jointList limited ok f ws g' vs') ok f g' ∧
    ∀ xs, Cross U limited xs ok f g' → (jointList limited ok f ws g' vs').length≤xs.length :=
  ⟨(direction r a v b).mpr (fun _ m => m),fun _ h =>
    List.Nodup.length_le_of_subset ((HistoryBranchAugment.once n).filter _)
      ((direction r a v b).mp h)⟩

#print axioms member
#print axioms criterion
#print axioms direction
#print axioms optimal
end HistoryTripleSample
end Envelope
