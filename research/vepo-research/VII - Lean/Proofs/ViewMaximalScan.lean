import ViewMaximalIdentity
namespace Envelope
namespace HistoryMaximal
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
variable [DecidableEq K] [DecidableEq J]

def inspect (rev : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (key : Pattern n → K) :=
  if rev then HistoryFiniteComparison.pair xs ok id key else HistoryFiniteComparison.pair xs ok key id

theorem inspection : inspect rev xs ok key=true ↔
    if rev then Uniform E xs ok id key else Uniform E xs ok key id := by
  cases rev <;> exact HistoryFiniteComparison.valid

theorem congruent (a : HistoryAdaptiveStatic.Same key second) :
    inspect rev xs ok key=true ↔ inspect rev xs ok second=true := by
  have b : HistoryAdaptiveStatic.Same (@id (Pattern n)) id := fun _ _ => Iff.rfl
  rw [inspection (E:=Unit),inspection (E:=Unit)]
  cases rev
  · exact HistoryAdaptiveStatic.transfer a b
  exact HistoryAdaptiveStatic.transfer b a

variable [DecidableEq R]
theorem focused (r : HistoryAdaptiveCell.Rich f)
    (h : ∀ tree, Checked limited ok f tree → inspect rev xs ok (record f tree)=true) :
    Against E rev limited xs ok f := by
  obtain ⟨tree,a,b⟩ := HistoryAdaptiveFocus.identity (limited:=limited) (ok:=ok) r
  have i : Identified ok (record f tree) := fun x _ y e => (b x y e).symm
  have v := (inspection (E:=E)).mp (h tree a)
  have c : Contains xs ok := by
    cases rev
    · exact ((ViewProtected.forward i).mp v).1
    exact ((ViewProtected.reverse i).mp v).1
  intro t u
  apply (covered c).mpr
  intro z
  exact elevate r (fun j p => (covered (E:=E) c).mp (inspection.mp (h j p)) z) t u

theorem scans (a : HistoryClassBasis.Complete f pool) (r : HistoryAdaptiveCell.Rich f) :
    (HistoryFiniteComparison.keys limited ok f pool).all (inspect rev xs ok)=true ↔
      Against E rev limited xs ok f := by
  rw [List.all_eq_true]
  constructor
  · intro h
    apply focused r
    intro tree b
    obtain ⟨s,w,l,i⟩ := describe b
    obtain ⟨k,m,e⟩ := exhaustive a l
    exact (congruent i).mpr ((congruent e).mpr (h k m))
  intro h k m
  obtain ⟨s,w,b,rfl⟩ := HistoryFiniteComparison.sound a.1 m
  obtain ⟨tree,l,i⟩ := realize r b
  exact (congruent i).mp (inspection.mpr (h tree l.1))

#print axioms inspection
#print axioms congruent
#print axioms focused
#print axioms scans
end HistoryMaximal
end Envelope
