import ViewJointBasisLaw
namespace Envelope
namespace HistoryJointBasis
open HistoryPrincipal
open HistoryMaximal
open HistoryFiniteComparison
open HistoryClassBasis
open HistoryAdaptiveStatic
open HistoryAdaptiveFocus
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


variable {pool ref : List Word} {z : Pattern n}

variable {table : Pattern n → Option (Pattern n)}

variable {top : Script R}

variable {obs : Pattern n → Word → Bool}
theorem jointMatch (n : Nat) : Match (n:=n) bothBits answer :=
  fun _ o _ _ => (jointSame o).symm

theorem jointIDs (n : Nat) : HistoryClassBasis.Complete (n:=n) answer (poolFor n) :=
  HistoryPrincipal.change (jointMatch n) (complete n)

theorem countPool (n : Nat) : (poolFor n).length=2*(cube n).length := by
  simp [poolFor,Nat.two_mul]

theorem lengthCopies (l : List (Fin n)) (d : Nat) : (copies l d).length=d*l.length := by
  induction d with
  | zero => simp [copies]
  | succ d ih => simp [copies,ih,Nat.succ_mul,Nat.add_comm]

theorem size (z : Pattern n) :
    (padded z).length=n+2*((n+1)*(positive z).length) := by
  simp [padded,HistoryBranchTest.scan,lengthCopies,Nat.two_mul]

def firstTwo (i : Fin 3) := decide (i.val<2)

theorem padding :
    ¬HistoryClassBasis.Complete (n:=3) bothBits (rawPool 3) := by
  have f : calibrate (n:=3) bothBits [padded firstTwo] (rawPool 3)=false := by
    decide +kernel
  intro h
  have o : Over (HistoryBranchClass.allowed 3) (padded firstTwo) :=
    HistoryBranchTest.permitted _ _
  have q := (localTest (n:=3) (f:=bothBits) (ref:=[padded firstTwo]) (pool:=rawPool 3)).mpr
    (by simpa using h.2 _ o)
  exact Bool.false_ne_true (f.symm.trans q)

theorem two :
    HistoryClassBasis.Complete (n:=2) bothBits (rawPool 2) :=
  (HistoryClassBasis.calibrated (complete 2) (rawLegal 2)).mp (by decide +kernel)

variable [DecidableEq (Nat → Prop)]

theorem jointToRaw :
    validate limited xs ok bothBits (poolFor n) rawBit (rawPool n)=true ↔
      Cross E limited xs ok answer HistoryBranchRaw.raw :=
  bridge (jointMatch n) (rawMatch n) HistoryAdaptiveSample.jointFamily.reads
    HistoryAdaptiveSample.rawFamily.reads (complete n) (rawComplete n)

theorem rawToJoint :
    validate limited xs ok rawBit (rawPool n) bothBits (poolFor n)=true ↔
      Cross E limited xs ok HistoryBranchRaw.raw answer :=
  bridge (rawMatch n) (jointMatch n) HistoryAdaptiveSample.rawFamily.reads
    HistoryAdaptiveSample.jointFamily.reads (rawComplete n) (complete n)

theorem jointToReduced :
    validate limited xs ok bothBits (poolFor n) reducedBit (reducedPool n)=true ↔
      Cross E limited xs ok answer answers :=
  bridge (jointMatch n) (reducedMatch n) HistoryAdaptiveSample.jointFamily.reads
    reducedReads (complete n) (reducedComplete n)

theorem reducedToJoint :
    validate limited xs ok reducedBit (reducedPool n) bothBits (poolFor n)=true ↔
      Cross E limited xs ok answers answer :=
  bridge (reducedMatch n) (jointMatch n) reducedReads
    HistoryAdaptiveSample.jointFamily.reads (reducedComplete n) (complete n)

#print axioms two
#print axioms jointToReduced
#print axioms reducedToJoint
#print axioms jointMatch
#print axioms jointIDs
#print axioms countPool
#print axioms lengthCopies
#print axioms size
#print axioms padding
#print axioms jointToRaw
#print axioms rawToJoint
end HistoryJointBasis
end Envelope
