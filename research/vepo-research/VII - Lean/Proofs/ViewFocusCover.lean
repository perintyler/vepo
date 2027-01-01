import ViewFocusBase
namespace Envelope
namespace HistoryAdaptiveFocus
open HistoryAdaptiveCell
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

variable {dest : Script J} {k₁ : Pattern n → K} {k₂ : Pattern n → J}

variable [DecidableEq R] [DecidableEq J]
theorem elevate (r : HistoryAdaptiveCell.Rich f)
    (h : ∀ tree, Checked limited ok f tree → Detects xs (record f tree)) :
    Detect xs limited ok f := by
  intro tree p d x y e
  obtain ⟨t,a,b⟩ := focus r p x
  exact h t a (fun u m v l j => d u m v l (finer b _ _ j))
    x y ((b x y).mpr (.inr ⟨rfl,e⟩))

theorem coverage (r : HistoryAdaptiveCell.Rich f) (q : HistoryAdaptiveCell.Rich g')
    (h : Compare E limited xs ok f g') :
    Contains xs ok ∧ ((∃ x, ok x=true) → Detect xs limited ok f) ∧
      (Multiple ok → Detect xs limited ok g') := by
  obtain ⟨t,p,i⟩ := identity (ok:=ok) (limited:=limited) r
  obtain ⟨u,l,j⟩ := identity (ok:=ok) (limited:=limited) q
  have a : Identified ok (record f t) := fun x _ y e => (i x y e).symm
  have c := (containsIff a).mp (ViewSample.law.mp (h t p u l)).1
  refine ⟨c,fun z => elevate r ?_,fun z => elevate q ?_⟩
  · intro w b d x y e
    have m : OnSample xs (record f w) (record g' u) :=
      fun s m v k o => congrArg _ (d s m v k o)
    exact j x y (((ViewSample.law.mp (h w b u l)).2 z (sampleCheck.mpr m)).1 _ _ e)
  intro w b d x y e
  obtain ⟨s,v,m,k,o⟩ := z
  have l₁ : OnSample xs (record f t) (record g' w) := fun _ _ _ _ e => congrArg _ (i _ _ e)
  have l₂ : OnSample xs (record g' w) (record f t) :=
    fun x m y l a => congrArg _ (d x m y l a)
  have t₁ := (ViewSample.law.mp (h t p w b)).2 ⟨s,m⟩ (sampleCheck.mpr l₁)
  have t₂ := (t₁.2 (sampleCheck.mpr l₂)).resolve_right (fun z =>
    o (d s (c s m) v (c v k) (z s v m k)))
  exact i _ _ (t₂ x y e)

theorem representative (r : HistoryAdaptiveCell.Rich f) (a : Detect xs limited ok f)
    (p : HistoryAdaptiveSample.Allowed limited ok f tree)
    (d : s≠t) (e : record f tree s=record f tree t) :
    ∃ x∈xs, record f tree s=record f tree x := by
  obtain ⟨x,m,_,_,_,l,_⟩ := (detection r).mp a _ _ (cellOf p d e)
  exact ⟨x,m,HistoryAdaptiveSample.path.mpr l⟩

#print axioms elevate
#print axioms coverage
#print axioms representative
end HistoryAdaptiveFocus
end Envelope
