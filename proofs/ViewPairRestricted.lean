import ViewPairSupport
namespace Envelope
namespace HistoryMenuPair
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
def Compare (E : Type) (limited jnt : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool) :=
  if jnt then EveryPair E xs ok (Allow limited ok (Joint n)) (Joint n)
  else EveryPair E xs ok (Allow limited ok (Raw n)) (Raw n)

theorem necessary [DecidableEq K] (c : Channel f) (p : Represents f F)
    (h : EveryPair E xs ok (Allow true ok F) F) : ValidMenus U false xs ok F := by
  have r := rich (limited:=true) (ok:=ok) c p
  obtain ⟨a,b⟩ := (criterion r).mp h
  exact (HistoryMenuCatalog.criterion c p).mpr
    ⟨a,fun z ws o i => detects r (b z) ⟨o,fun _ => i⟩⟩

theorem raw :
    EveryPair E xs ok (Allow true ok (Raw n)) (Raw n) ↔
      ValidMenus U false xs ok (Raw n) := by
  refine ⟨necessary (rawChannel n) rawRep,?_⟩
  intro h
  obtain ⟨a,b⟩ := HistoryMenuCatalog.raw.mp h
  apply (criterion (rich (rawChannel n) rawRep)).mpr
  exact ⟨a,fun z _ l _ _ => liftImplication (rawLoad l.1 (l.2 rfl) (b z))⟩

theorem joint :
    EveryPair E xs ok (Allow true ok (Joint n)) (Joint n) ↔
      ValidMenus U false xs ok (Joint n) := by
  refine ⟨necessary (jointChannel n) jointRep,?_⟩
  intro h
  obtain ⟨a,b⟩ := HistoryMenuCatalog.joint.mp h
  apply (criterion (rich (jointChannel n) jointRep)).mpr
  exact ⟨a,fun z _ l _ _ => liftImplication (jointLoad l.1 (l.2 rfl) (b z) z)⟩

theorem restricted :
    Compare E true jnt xs ok ↔ HistoryMenuCatalog.select false jnt ok ⊆ xs := by
  rw [← HistoryMenuCatalog.inclusion (E:=Unit)]
  cases jnt
  · exact raw
  exact joint

theorem anyFull [DecidableEq K] (r : Rich allowed F)
    (a : Contains xs ok) (h : (∃ x, ok x=true) → Full xs) :
    EveryPair E xs ok allowed F :=
  (criterion r).mpr ⟨a,fun z _ _ _ _ b x y => b x (h z x) y (h z y)⟩

theorem fullRaw :
    EveryPair E xs ok (Allow false ok (Raw n)) (Raw n) ↔
      Contains xs ok ∧ ((∃ x, ok x=true) → Full xs) := by
  have r := rich (limited:=false) (ok:=ok) (rawChannel n) rawRep
  refine ⟨fun h => ?_,fun h => anyFull r h.1 h.2⟩
  obtain ⟨a,b⟩ := (criterion r).mp h
  apply (HistoryAllMenus.raw (E:=E) (rev:=false)).mp
  apply (general (existsMenu (rawChannel n) rawRep ok)).mpr
  exact ⟨a,fun z _ o => detects r (b z) ⟨o,by simp⟩⟩

#print axioms necessary
#print axioms raw
#print axioms joint
#print axioms restricted
#print axioms anyFull
#print axioms fullRaw
end HistoryMenuPair
end Envelope
