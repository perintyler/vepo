import ViewAdaptiveGap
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
def Cross (E : Type) (limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    [DecidableEq R] [DecidableEq J] (f : Pattern n → Word → R) (g : Pattern n → Word → J) :=
  ∀ t, Allowed limited ok f t → ∀ u, Allowed limited ok g u →
    Uniform E xs ok (record f t) (record g u)

theorem sufficient [DecidableEq R] [DecidableEq J] {other : Pattern n → Pattern n → Prop}
    (a : Family f rel) (b : Family g' other)
    (h : Against E false limited xs ok f) (k : Against U false limited xs ok g') :
    Cross E limited xs ok f g' := by
  obtain ⟨c,l⟩ := (HistoryAdaptiveSample.law a).mp h
  have m := ((HistoryAdaptiveSample.law b).mp k).2
  intro t p u q
  apply ViewSample.law.mpr
  exact ⟨fun x v => ⟨x,c x v,v,rfl⟩,fun z v =>
    ⟨liftImplication (loaded a (l z) p) (sampleCheck.mp v),
      fun r => .inl (liftImplication (loaded b (m z) q) (sampleCheck.mp r))⟩⟩

theorem necessary [DecidableEq R] [DecidableEq J] (a : Reads g')
    (h : Cross E limited xs ok f g') : Against E false limited xs ok f := by
  obtain ⟨v,q,i⟩ := available (limited:=limited) (ok:=ok) a
  intro t l
  obtain ⟨c,p⟩ := ViewSample.law.mp (h t l v q)
  change Uniform E xs ok (record f t) id
  apply ViewSample.law.mpr
  refine ⟨c,fun z b => ⟨?_,fun _ => .inl (fun _ _ e => congrArg _ e)⟩⟩
  have u := ViewProtected.clear.mp b
  have k : OnSample xs (record f t) (record g' v) :=
    fun x m y r e => congrArg _ (u x m y r e)
  exact fun x y e => i x y ((p z (sampleCheck.mpr k)).1 x y e)

def Mixed (E : Type) (limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool) :=
  Cross E limited xs ok rawBit bothBits ∧ Cross E limited xs ok bothBits rawBit ∧
  Cross E limited xs ok rawBit reducedBit ∧ Cross E limited xs ok reducedBit rawBit ∧
  Cross E limited xs ok bothBits reducedBit ∧ Cross E limited xs ok reducedBit bothBits

theorem law :
    Mixed E limited xs ok ↔ HistoryAdaptiveSample.sample false limited ok ⊆ xs := by
  constructor
  · exact fun h => rawCriterion.mp (necessary jointFamily.reads h.1)
  intro h
  have a := (rawCriterion (E:=E)).mpr h
  have b := (HistoryAdaptiveSample.criterion (E:=E)).mpr h
  have c := rawStronger (U:=E) a
  exact ⟨sufficient rawFamily jointFamily a b,sufficient jointFamily rawFamily b a,
    sufficient rawFamily family a c,sufficient family rawFamily c a,
    sufficient jointFamily family b c,sufficient family jointFamily c b⟩

theorem minimum (E U : Type) (limited : Bool) (ok : Pattern n → Bool) :
    Mixed E limited (HistoryAdaptiveSample.sample false limited ok) ok ∧
    ∀ xs, Mixed U limited xs ok → (HistoryAdaptiveSample.sample false limited ok).length≤xs.length :=
  ⟨law.mpr (fun _ m => m),fun _ h => (HistoryAdaptiveSample.optimal E U false limited ok).2.2 _
    (.inr (rawCriterion.mpr (law.mp h)))⟩

#print axioms sufficient
#print axioms necessary
#print axioms law
#print axioms minimum
end HistoryAdaptiveReduced
end Envelope
