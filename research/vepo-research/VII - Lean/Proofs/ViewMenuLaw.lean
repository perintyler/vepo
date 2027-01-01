import ViewMenuEdge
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

def Raw (n : Nat) := replies (n:=n) rawBit
def Joint (n : Nat) := replies (n:=n) bothBits
def Pair (joint : Bool) (s t : Pattern n) :=
  Required s t ∧ (joint=true → Above s t)

theorem rawRep : Represents HistoryBranchRaw.raw (Raw n) :=
  fun _ o _ _ => rawBitLaw o

theorem jointRep : Represents answer (Joint n) :=
  fun _ o _ _ => bitLaw o

theorem raw :
    ValidMenus E rev xs ok (Raw n) ↔
      Contains xs ok ∧ (Need rev ok → Endpoints xs ok (Pair false)) := by
  rw [criterion (rawChannel n) rawRep]
  apply and_congr_right
  intro _
  constructor
  · intro h m x y u v r
    have d := Ne.symm (HistoryBranchLocal.ne r.1)
    exact force rawRep (h m) ((HistoryBranchEdge.rawLaw d).mpr r.1) d u v
  intro h m ws o a
  exact detect (rawChannel n) rawRep o a (fun x y u v r _ => h m x y u v ⟨r,by simp⟩)

theorem aboveOnly (o : LegalList n ws) (a : Identified ok (Joint n ws))
    (z : ∃ x, ok x=true) (r : Required s t) (e : EqualOn answer s t ws) : Above s t := by
  apply Classical.byContradiction
  intro b
  obtain ⟨i,h⟩ := bottom r b
  obtain ⟨x,m⟩ := z
  have v : EqualOn answer (zero n) (point i) ws := by
    rcases h with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
    · exact e
    exact fun w j => (e w j).symm
  exact flipNe x i (a x m _ ((bitLaw o).mp (fun w j => parallel (o w j) (v w j) x)))

theorem joint :
    ValidMenus E rev xs ok (Joint n) ↔
      Contains xs ok ∧ (Need rev ok → Endpoints xs ok (Pair true)) := by
  rw [criterion (jointChannel n) jointRep]
  apply and_congr_right
  intro _
  constructor
  · intro h m x y u v r
    have d := Ne.symm (HistoryBranchLocal.ne r.1)
    exact force jointRep (h m) (above (jointChannel n) r.1 (r.2 rfl)) d u v
  intro h m ws o a
  exact detect (jointChannel n) jointRep o a (fun x y u v r e =>
    h m x y u v ⟨r,fun _ => aboveOnly o a (active m) r e⟩)

def Valid (E : Type) (rev joint : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool) :=
  if joint then ValidMenus E rev xs ok (Joint n) else ValidMenus E rev xs ok (Raw n)

theorem law {jnt : Bool} :
    Valid E rev jnt xs ok ↔
      Contains xs ok ∧ (Need rev ok → Endpoints xs ok (Pair jnt)) := by
  cases jnt
  · exact raw
  exact joint

#print axioms rawRep
#print axioms jointRep
#print axioms raw
#print axioms aboveOnly
#print axioms joint
#print axioms law
end HistoryMenuCatalog
end Envelope
