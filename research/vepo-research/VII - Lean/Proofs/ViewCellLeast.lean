import ViewCellLaw
namespace Envelope
namespace HistoryAdaptiveCell
open HistoryTripleSample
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
open Classical in
noncomputable def core (rev limited : Bool) (ok : Pattern n → Bool) (f : Pattern n → Word → R) :=
  (cube n).filter fun s => decide (RequiredInput rev limited ok f s)

theorem member : s∈core rev limited ok f ↔ RequiredInput rev limited ok f s := by
  classical
  simp [core,HistoryBranchMask.listed]

variable [DecidableEq R]

theorem included (r : Rich f) (a : Against E rev limited xs ok f) :
    core rev limited ok f ⊆ xs := by
  obtain ⟨c,h⟩ := (law r).mp a
  intro s m
  rcases member.mp m with l|⟨z,u,t,v,b⟩
  · exact c s l
  exact twoCell b u v (h z)

theorem delete (r : Rich f) :
    Against E rev limited (omitOne s) ok f ↔ s∉core rev limited ok f := by
  constructor
  · exact fun h m => (memOmit.mp (included r h m)) rfl
  intro h
  apply (law r).mpr
  refine ⟨fun x m => memOmit.mpr ?_,fullExcept (fun p => h (member.mpr p))⟩
  intro e
  exact h (member.mpr (.inl (e ▸ m)))

theorem intersection (r : Rich f) :
    s∈core rev limited ok f ↔ ∀ xs, Against E rev limited xs ok f → s∈xs := by
  refine ⟨fun h _ a => included r a h,fun p => ?_⟩
  exact Classical.byContradiction fun z => memOmit.mp (p _ ((delete r).mpr z)) rfl

def HasLeast (E : Type) (rev limited : Bool) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) :=
  ∃ l, Against E rev limited l ok f ∧ ∀ xs, Against E rev limited xs ok f → l ⊆ xs

theorem mono (r : Rich f) (a : Against E rev limited xs ok f) (b : xs ⊆ ys) :
    Against U rev limited ys ok f := by
  obtain ⟨c,h⟩ := (law r).mp a
  refine (law r).mpr ⟨fun x m => b (c x m),?_⟩
  intro z w s v
  obtain ⟨x,m,y,l,p⟩ := h z w s v
  exact ⟨x,b m,y,b l,p⟩

theorem least (r : Rich f) :
    HasLeast E rev limited ok f ↔ Against U rev limited (core rev limited ok f) ok f := by
  constructor
  · rintro ⟨l,a,p⟩
    exact mono r a (fun _ m => (intersection (E:=E) r).mpr (fun _ h => p _ h m))
  exact fun h => ⟨_,mono r h (fun _ m => m),fun _ a => included r a⟩

#print axioms member
#print axioms included
#print axioms delete
#print axioms intersection
#print axioms mono
#print axioms least
end HistoryAdaptiveCell
end Envelope
