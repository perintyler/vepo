import ViewFinitePair
namespace Envelope
namespace HistoryFiniteComparison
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
variable [DecidableEq R]

def separates (f : Pattern n → Word → R) (pool : List Word) :=
  isolates (fun _ => true) (record f (HistoryAdaptiveSample.fixed pool))

theorem rich (o : LegalList n pool) (h : separates f pool=true) : HistoryAdaptiveCell.Rich f := by
  refine ⟨HistoryAdaptiveSample.fixed pool,fun _ => by rwa [fixedRoute],?_⟩
  exact fun x y e => ((isolated.mp h) x rfl y e).symm

theorem necessary (a : HistoryClassBasis.Complete f pool) (r : HistoryAdaptiveCell.Rich f) :
    separates f pool=true := by
  obtain ⟨tree,o,d⟩ := r
  apply isolated.mpr
  intro x _ y p
  rw [HistoryAdaptiveSample.path,fixedRoute] at p
  obtain ⟨l,b,e⟩ := HistoryClassBasis.compile a (o x) x
  exact (d x y (HistoryAdaptiveSample.path.mpr ((e y).mp (fun w m => p w (b m))))).symm

variable [DecidableEq J]
def validate (limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) (pool : List Word) (g : Pattern n → Word → J) (ref : List Word) :=
  (keys limited ok f pool).all fun a =>
    (keys limited ok g ref).all fun b => pair xs ok a b

theorem required (r : HistoryAdaptiveCell.Rich f) (q : HistoryAdaptiveCell.Rich g')
    (o : LegalList n pool) (p : LegalList n ref) (h : Cross E limited xs ok f g') :
    validate limited xs ok f pool g' ref=true := by
  apply List.all_eq_true.mpr
  intro a l
  obtain ⟨s,ws,u,rfl⟩ := sound o l
  apply List.all_eq_true.mpr
  intro b m
  obtain ⟨t,vs,v,rfl⟩ := sound p m
  exact valid.mpr ((HistoryAdaptiveStatic.law (E:=E) r q).mpr h s ws u t vs v)

theorem law (r : HistoryAdaptiveCell.Rich f) (q : HistoryAdaptiveCell.Rich g')
    (a : HistoryClassBasis.Complete f pool) (b : HistoryClassBasis.Complete g' ref) :
    validate limited xs ok f pool g' ref=true ↔ Cross E limited xs ok f g' := by
  refine ⟨fun h => ?_,required r q a.1 b.1⟩
  apply (HistoryAdaptiveStatic.law (E:=E) r q).mp
  intro s ws u t vs v
  obtain ⟨k,l,i⟩ := exhaustive a u
  obtain ⟨j,m,e⟩ := exhaustive b v
  have c := List.all_eq_true.mp (List.all_eq_true.mp h k l) j m
  exact (HistoryAdaptiveStatic.transfer (U:=E) i e).mpr (valid.mp c)

theorem decision (a : HistoryClassBasis.Complete f pool) (b : HistoryClassBasis.Complete g' ref) :
    (separates f pool && separates g' ref && validate limited xs ok f pool g' ref)=true ↔
      HistoryAdaptiveCell.Rich f ∧ HistoryAdaptiveCell.Rich g' ∧ Cross E limited xs ok f g' := by
  simp only [Bool.and_eq_true]
  constructor
  · rintro ⟨⟨h,p⟩,c⟩
    have r := rich a.1 h
    have q := rich b.1 p
    exact ⟨r,q,(law r q a b).mp c⟩
  rintro ⟨r,q,h⟩
  exact ⟨⟨necessary a r,necessary b q⟩,required r q a.1 b.1 h⟩

#print axioms rich
#print axioms necessary
#print axioms required
#print axioms law
#print axioms decision
end HistoryFiniteComparison
end Envelope
