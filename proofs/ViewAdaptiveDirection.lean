import ViewAdaptiveMixed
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
variable [DecidableEq R] [DecidableEq J] {other : Pattern n → Pattern n → Prop}

theorem requiredTarget (a : Reads f) (b : Family g' other)
    (h : Cross E limited xs ok f g') : Against E true limited xs ok g' := by
  obtain ⟨t,p,i⟩ := available (limited:=limited) (ok:=ok) a
  obtain ⟨v,q,_⟩ := available (limited:=limited) (ok:=ok) b.reads
  have l : Identified ok (record f t) := fun x _ y e => (i x y e).symm
  have c := (containsIff l).mp (ViewSample.law.mp (h t p v q)).1
  intro v q
  apply (covered c).mpr
  rintro ⟨x,y,m,l,d⟩ r
  have u := ViewSample.law.mp (h t p v q)
  have g : OnSample xs (record f t) (record g' v) :=
    fun x _ y _ e => congrArg _ (i x y e)
  have j : OnSample xs (record g' v) (record f t) :=
    fun x m y n e => congrArg _ (r x m y n e)
  have k := ((u.2 ⟨x,m⟩ (sampleCheck.mpr g)).2 (sampleCheck.mpr j)).resolve_right
    (fun z => d (r x (c x m) y (c y l) (z x y m l)))
  exact fun x y e => i x y (k x y e)

theorem direction (a : Family f rel) (b : Family g' other) :
    Cross E limited xs ok f g' ↔
      Against E false limited xs ok f ∧ Against E true limited xs ok g' := by
  refine ⟨fun h => ⟨necessary b.reads h,requiredTarget a.reads b h⟩,?_⟩
  rintro ⟨h,k⟩ t p u q
  obtain ⟨c,l⟩ := (HistoryAdaptiveSample.law a).mp h
  have m := ((HistoryAdaptiveSample.law b).mp k).2
  apply ViewSample.law.mpr
  refine ⟨fun x v => ⟨x,c x v,v,rfl⟩,fun z v =>
    ⟨liftImplication (loaded a (l z) p) (sampleCheck.mp v),?_⟩⟩
  intro w
  by_cases d : Multiple ok
  · exact .inl (liftImplication (loaded b (m d) q) (sampleCheck.mp w))
  exact .inr (fun x y s t => congrArg _ (Classical.byContradiction fun r => d ⟨x,y,s,t,r⟩))

#print axioms requiredTarget
#print axioms direction
end HistoryAdaptiveReduced
end Envelope
