import ViewTopCompare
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
open Cache.ViewCertificate Cache.ViewMerge Cache.ViewBundle Cache.ViewRefine

def OnSample (xs : List (Pattern n)) (a : Pattern n → K) (b : Pattern n → J) :=
  ∀ x∈xs, ∀ y∈xs, a x=a y → b x=b y

def EveryPair (E : Type) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (allowed : List Word → Prop) [DecidableEq K] (F : List Word → Pattern n → K) :=
  ∀ w, allowed w → ∀ u, allowed u → Uniform E xs ok (F w) (F u)

def Reflects (xs : List (Pattern n)) (allowed : List Word → Prop)
    (F : List Word → Pattern n → K) :=
  ∀ w, allowed w → ∀ u, allowed u →
    OnSample xs (F w) (F u) → Coarsens (F w) (F u)

def Rich (allowed : List Word → Prop) (F : List Word → Pattern n → K) :=
  ∃ w, allowed w ∧ Coarsens (F w) id

theorem sampleCheck [DecidableEq K] [DecidableEq J] {b : Pattern n → J} :
    mismatch xs key b=none ↔ OnSample xs key b := by
  refine ⟨fun h _ m _ l => Cache.ViewProbes.agree h m l,?_⟩
  intro h
  cases p : mismatch xs key b with
  | none => rfl
  | some pair =>
    obtain ⟨i,j⟩ := pair
    obtain ⟨m,l,e,z⟩ := ViewMinimum.witness p
    exact (z (h _ m _ l e)).elim

theorem criterion [DecidableEq K] (r : Rich allowed F) :
    EveryPair E xs ok allowed F ↔ Contains xs ok ∧ ((∃ x, ok x=true) → Reflects xs allowed F) := by
  constructor
  · intro h
    obtain ⟨w,o,i⟩ := r
    have l : Identified ok (F w) := fun x _ y e => (i x y e).symm
    exact ⟨(containsIff l).mp ((ViewSample.law.mp (h w o w o)).1),
      fun z v a u b p => ((ViewSample.law.mp (h v a u b)).2 z (sampleCheck.mpr p)).1⟩
  rintro ⟨a,h⟩ v o u l
  apply ViewSample.law.mpr
  exact ⟨fun x m => ⟨x,a x m,m,rfl⟩,fun z p =>
    ⟨h z v o u l (sampleCheck.mp p),fun b => .inl (h z u l v o (sampleCheck.mp b))⟩⟩

theorem detects (r : Rich allowed F) (h : Reflects xs allowed F) (o : allowed ws) :
    Detects xs (F ws) := by
  obtain ⟨w,p,i⟩ := r
  intro a x y e
  exact i x y (h ws o w p (fun s m t l u => congrArg _ (a s m t l u)) x y e)

def Allow (limited : Bool) (ok : Pattern n → Bool) (F : List Word → Pattern n → K)
    (ws : List Word) := LegalList n ws ∧ (limited=true → Identified ok (F ws))

theorem rich (c : Channel f) (p : Represents f F) :
    Rich (Allow limited ok F) F := by
  obtain ⟨w,o,a⟩ := existsMenu c p (fun _ => true)
  exact ⟨w,⟨o,fun _ x _ => a x rfl⟩,fun x y e => (a x rfl y e).symm⟩

#print axioms sampleCheck
#print axioms criterion
#print axioms detects
#print axioms rich
end HistoryMenuPair
end Envelope
