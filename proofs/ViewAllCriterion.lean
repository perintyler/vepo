import ViewMenuExamples
namespace Envelope
namespace HistoryAllMenus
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

def Every (E : Type) (rev : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    [DecidableEq K] (F : List Word → Pattern n → K) :=
  ∀ ws, LegalList n ws →
    if rev then Uniform E xs ok id (F ws) else Uniform E xs ok (F ws) id

def AllCollisions (xs : List (Pattern n)) (F : List Word → Pattern n → K) :=
  ∀ ws, LegalList n ws → Detects xs (F ws)

theorem covered [DecidableEq K] (a : Contains xs ok) :
    (if rev then Uniform E xs ok id key else Uniform E xs ok key id) ↔
      (Need rev ok → Detects xs key) := by
  cases rev
  · change Uniform E xs ok key id ↔ ((∃ x, ok x=true) → Detects xs key)
    rw [ViewSample.law,ViewSample.Adequate]
    exact ⟨fun p z h => (p.2 z (ViewProtected.clear.mpr h)).1,
      fun p => ⟨fun x h => ⟨x,a x h,h,rfl⟩,
        fun z h => ⟨p z (ViewProtected.clear.mp h),fun _ => .inl (fun _ _ e => congrArg key e)⟩⟩⟩
  change Uniform E xs ok id key ↔ (Multiple ok → Detects xs key)
  rw [ViewSample.law,ViewSample.Adequate,containsIff trivially]
  constructor
  · rintro p ⟨x,y,m,l,d⟩ h
    exact ((p.2 ⟨x,m⟩ coherent).2 (ViewProtected.clear.mpr h)).resolve_right
      (fun u => d (h x (a x m) y (a y l) (u x y m l)))
  intro h
  refine ⟨a,fun _ _ => ⟨fun _ _ e => congrArg key e,fun g => ?_⟩⟩
  by_cases b : Multiple ok
  · exact .inl (h b (ViewProtected.clear.mp g))
  exact .inr (fun x y u v => congrArg key (Classical.byContradiction fun d => b ⟨x,y,u,v,d⟩))

theorem general [DecidableEq K] (h : ∃ ws, LegalList n ws ∧ Identified ok (F ws)) :
    Every E rev xs ok F ↔ Contains xs ok ∧ (Need rev ok → AllCollisions xs F) := by
  constructor
  · intro z
    obtain ⟨ws,o,i⟩ := h
    have a : Contains xs ok := by
      have l := z ws o
      cases rev
      · exact ((ViewProtected.forward i).mp l).1
      exact ((ViewProtected.reverse i).mp l).1
    exact ⟨a,fun b w l => (covered a).mp (z w l) b⟩
  exact fun h w l => (covered h.1).mpr (fun b => h.2 b w l)

#print axioms covered
#print axioms general
end HistoryAllMenus
end Envelope
