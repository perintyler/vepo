import ViewJointDistinct
namespace Envelope
namespace HistoryJointLower
open HistoryCanonical
open HistoryJointBasis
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

variable {b' : Bool} {v' : Word}

open HistoryBranchJoint
variable {q : Pattern n}
theorem countVia {α β : Type} {f : α → β → Prop} {l : List α} {r : List β}
    (u : ∀ x y w, f x w → f y w → x=y) (p : l.Nodup)
    (h : ∀ x∈l, ∃ w∈r, f x w) : l.length≤r.length := by
  classical
  let name : β → Option α := fun w =>
    if e : ∃ x, f x w then some (Classical.choose e) else none
  have b : (l.map some) ⊆ r.map name := by
    intro x m
    obtain ⟨a,t,rfl⟩ := List.mem_map.mp m
    obtain ⟨w,k,z⟩ := h a t
    have e : ∃ x, f x w := ⟨a,z⟩
    refine List.mem_map.mpr ⟨w,k,?_⟩
    simp only [name,dite_eq_left e]
    exact congrArg some (u _ _ w (Classical.choose_spec e) z)
  have d : (l.map some).Nodup := p.map _ (fun _ _ t e => t (Option.some.inj e))
  simpa using d.length_le_of_subset b

theorem required (c : HistoryClassBasis.Complete (n:=n) bothBits pool) :
    ∀ d∈labels n, ∃ w∈pool, Has d w := by
  intro d m
  rcases List.mem_append.mp m with p|p
  · obtain ⟨z,h,rfl⟩ := List.mem_map.mp p
    have a := minorIff.mp (List.mem_filter.mp h).2
    obtain ⟨w,l,t⟩ := upper c a
    exact ⟨w,l,by simpa [Has] using And.intro a t⟩
  obtain ⟨z,h,rfl⟩ := List.mem_map.mp p
  have a := majorIff.mp (List.mem_filter.mp h).2
  obtain ⟨w,l,t⟩ := middle c a
  exact ⟨w,l,by simpa [Has] using And.intro a t⟩

theorem lower (c : HistoryClassBasis.Complete (n:=n) bothBits pool) :
    (labels n).length≤pool.length :=
  countVia (f:=Has) (fun _ _ _ => unique) (labelsOnce n) (required c)

theorem lowerIDs (c : HistoryClassBasis.Complete (n:=n) answer pool) :
    (labels n).length≤pool.length :=
  lower (HistoryPrincipal.change (fun _ o _ _ => jointSame o) c)

#print axioms countVia
#print axioms required
#print axioms lower
#print axioms lowerIDs
end HistoryJointLower
end Envelope
