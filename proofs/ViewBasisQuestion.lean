import ViewStaticLaw
namespace Envelope
namespace HistoryClassBasis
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
def Preserves (f : Pattern n → Word → R) (s : Pattern n) (ws : List Word) (w : Word) :=
  ∀ x, EqualOn f s x ws → f s w=f x w

def Refines (f : Pattern n → Word → R) (pool : List Word) (w : Word) :=
  ∀ s z, f s w≠f z w → ∃ v∈pool, f s v≠f z v ∧ Preserves f s [w] v

def Complete (f : Pattern n → Word → R) (pool : List Word) :=
  LegalList n pool ∧ ∀ w, Over (HistoryBranchClass.allowed n) w → Refines f pool w

def Represents (f : Pattern n → Word → R) (pool : List Word) :=
  LegalList n pool ∧ ∀ ws, LegalList n ws → ∀ s, ∃ l : List Word, l ⊆ pool ∧
    ∀ x, EqualOn f s x l ↔ EqualOn f s x ws

theorem witness (a : ¬EqualOn f s z ws) : ∃ w∈ws, f s w≠f z w := by
  apply Classical.byContradiction
  intro h
  exact a fun w m => Classical.byContradiction fun d => h ⟨w,m,d⟩

theorem single (a : Represents f pool) : Complete f pool := by
  refine ⟨a.1,fun w o s z d => ?_⟩
  obtain ⟨l,b,e⟩ := a.2 [w] (by simpa [LegalList] using o) s
  obtain ⟨v,m,p⟩ := witness (fun h => d ((e z).mp h w (by simp)))
  exact ⟨v,b m,p,fun x h => (e x).mpr h v m⟩

theorem compile (a : Complete f pool) (o : LegalList n ws) (s : Pattern n) :
    ∃ l : List Word, l ⊆ pool ∧ ∀ x, EqualOn f s x l ↔ EqualOn f s x ws := by
  classical
  refine ⟨pool.filter (fun w => decide (Preserves f s ws w)),fun _ m => (List.mem_filter.mp m).1,fun x => ?_⟩
  constructor
  · intro e w m
    apply Classical.byContradiction
    intro d
    obtain ⟨v,p,b,h⟩ := a.2 w (o w m) s x d
    apply b
    apply e v
    refine List.mem_filter.mpr ⟨p,decide_eq_true ?_⟩
    exact fun y u => h y (by simpa [EqualOn] using u w m)
  intro h v p
  exact of_decide_eq_true (List.mem_filter.mp p).2 x h

theorem exactness : Complete f pool ↔ Represents f pool :=
  ⟨fun a => ⟨a.1,fun _ o => compile a o⟩,single⟩

#print axioms witness
#print axioms single
#print axioms compile
#print axioms exactness
end HistoryClassBasis
end Envelope
