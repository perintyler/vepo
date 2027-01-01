import ViewCellLeast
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
open HistoryTripleSample

theorem minimumExists (r : Rich f) (E : Type) (rev limited : Bool) (ok : Pattern n → Bool)
    [DecidableEq R] :
    ∃ l, Against E rev limited l ok f ∧ ∀ xs, Against E rev limited xs ok f → l.length≤xs.length := by
  apply HistoryAdaptiveFiber.least List.length
  refine ⟨cube n,(law r).mpr ⟨fun x _ => HistoryBranchMask.listed x,?_⟩⟩
  rintro _ w s ⟨_,⟨t,d,e⟩,_⟩
  exact ⟨s,HistoryBranchMask.listed s,t,HistoryBranchMask.listed t,d,fun _ _ => rfl,e⟩

theorem revealLaw {l : List (Pattern 2)} :
    Against E false false l permitOne reveal ↔ HistoryTripleSample.one∈l ∧ ∃ y∈l, y≠HistoryTripleSample.one := by
  rw [law HistoryTripleSample.rich]
  have c : Contains l permitOne ↔ HistoryTripleSample.one∈l := by simp [ViewProtected.Contains,permitOne]
  rw [c]
  constructor
  · rintro ⟨m,h⟩
    have z : Cell reveal [] HistoryTripleSample.one (exempt false permitOne) :=
      ⟨by simp [LegalList],⟨peak 2,twoRows.1,by simp [EqualOn]⟩,by simp [exempt]⟩
    obtain ⟨x,p,y,q,d,_⟩ := h ⟨HistoryTripleSample.one,by simp [permitOne]⟩ _ _ z
    by_cases a : x=HistoryTripleSample.one
    · exact ⟨m,y,q,fun e => d (a.trans e.symm)⟩
    exact ⟨m,x,p,a⟩
  rintro ⟨m,y,p,d⟩
  refine ⟨m,?_⟩
  rintro _ w x ⟨_,⟨t,u,e⟩,_⟩
  have a : w=[] := by
    cases w with
    | nil => rfl
    | cons v l => exact (u (e v (by simp))).elim
  subst w
  exact ⟨HistoryTripleSample.one,m,y,p,Ne.symm d,by simp [EqualOn]⟩

theorem lower {l : List (Pattern 2)} (a : Against E false false l permitOne reveal) :
    2≤l.length := by
  obtain ⟨p,y,q,d⟩ := revealLaw.mp a
  have h : [y,HistoryTripleSample.one].Nodup := by simp [d]
  exact h.length_le_of_subset (by simp [List.cons_subset,p,q])

theorem examplePair (E : Type) :
    Against E false false [HistoryTripleSample.one,peak 2] permitOne reveal ∧
    Against E false false [HistoryTripleSample.one,HistoryBranchEdge.zero 2] permitOne reveal ∧
    ¬HasLeast E false false permitOne reveal := by
  have a : Against E false false [HistoryTripleSample.one,peak 2] permitOne reveal :=
    revealLaw.mpr ⟨by simp,peak 2,by simp,Ne.symm twoRows.1⟩
  have b : Against E false false [HistoryTripleSample.one,HistoryBranchEdge.zero 2] permitOne reveal :=
    revealLaw.mpr ⟨by simp,HistoryBranchEdge.zero 2,by simp,Ne.symm twoRows.2.1⟩
  refine ⟨a,b,?_⟩
  rintro ⟨l,h,p⟩
  obtain ⟨_,x,m,d⟩ := revealLaw.mp h
  have u := p _ a m
  have v := p _ b m
  simp [d] at u v
  exact twoRows.2.2 (u.symm.trans v)

#print axioms minimumExists
#print axioms revealLaw
#print axioms lower
#print axioms examplePair
end HistoryAdaptiveCell
end Envelope
