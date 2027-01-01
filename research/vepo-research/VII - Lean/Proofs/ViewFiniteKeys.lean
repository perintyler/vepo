import ViewBasisStrict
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
theorem subset {α : Type} {l a : List α} (m : a∈selections l) : a ⊆ l := by
  induction l generalizing a with
  | nil => simp [selections] at m; simp [m]
  | cons x l ih =>
    simp only [selections,List.mem_append,List.mem_map] at m
    rcases m with m|⟨b,p,rfl⟩
    · exact fun _ q => List.mem_cons_of_mem _ (ih m q)
    exact List.cons_subset_cons _ (ih p)

def isolates [DecidableEq K] (ok : Pattern n → Bool) (key : Pattern n → K) :=
  (cube n).all fun x => !ok x || (cube n).all fun y =>
    decide (key x=key y → y=x)

theorem isolated [DecidableEq K] : isolates ok key=true ↔ Identified ok key := by
  simp only [isolates,List.all_eq_true,HistoryBranchMask.listed,forall_const,
    Bool.or_eq_true,Bool.not_eq_true',decide_eq_true_eq,Identified]
  grind

variable [DecidableEq R]
def keys (limited : Bool) (ok : Pattern n → Bool) (f : Pattern n → Word → R)
    (pool : List Word) :=
  ((cube n).flatMap fun s => (selections pool).map (pinKey f s)).filter
    (isolates (exempt limited ok))

theorem sound (o : LegalList n pool) (m : table∈keys limited ok f pool) :
    ∃ s ws, Ready limited ok f s ws ∧ pinKey f s ws=table := by
  obtain ⟨h,b⟩ := List.mem_filter.mp m
  obtain ⟨s,_,q⟩ := List.mem_flatMap.mp h
  obtain ⟨ws,d,rfl⟩ := List.mem_map.mp q
  exact ⟨s,ws,⟨fun v l => o v (subset d l),isolated.mp b⟩,rfl⟩

theorem exhaustive (a : HistoryClassBasis.Complete f pool) (r : Ready limited ok f s ws) :
    ∃ table∈keys limited ok f pool, HistoryAdaptiveStatic.Same (pinKey f s ws) table := by
  classical
  obtain ⟨l,b,c⟩ := HistoryClassBasis.compile a r.1 s
  let v := pool.filter fun w => decide (w∈l)
  have e (x) : EqualOn f s x v ↔ EqualOn f s x ws := by
    rw [← c x]
    exact ⟨fun h w p => h w (List.mem_filter.mpr ⟨b p,decide_eq_true p⟩),
      fun h w p => h w (of_decide_eq_true (List.mem_filter.mp p).2)⟩
  have i : HistoryAdaptiveStatic.Same (pinKey f s ws) (pinKey f s v) := by
    intro x y
    rw [pin,pin,e,e]
  refine ⟨_,List.mem_filter.mpr ⟨?_,isolated.mpr ((identified i).mp r.2)⟩,i⟩
  exact List.mem_flatMap.mpr ⟨s,HistoryBranchMask.listed _,List.mem_map.mpr ⟨v,chooseFilter ..,rfl⟩⟩

#print axioms subset
#print axioms isolated
#print axioms sound
#print axioms exhaustive
end HistoryFiniteComparison
end Envelope
