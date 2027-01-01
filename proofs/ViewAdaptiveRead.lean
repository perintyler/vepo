import ViewReducedSelector
namespace Envelope
namespace HistoryAdaptiveSample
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
abbrev Script (R : Type) := Transcript.Tree Word R Unit

def route (f : Pattern n → Word → R) (tree : Script R) (s : Pattern n) :=
  Transcript.trace (f s) tree

def record (f : Pattern n → Word → R) (tree : Script R) (s : Pattern n) :=
  (route f tree s).map (f s)

def Legal (f : Pattern n → Word → R) (tree : Script R) :=
  ∀ x, LegalList n (route f tree x)

theorem path :
    record f tree s=record f tree t ↔ EqualOn f s t (route f tree s) := by
  induction tree with
  | stop => simp [record,route,Transcript.trace,EqualOn]
  | ask w next ih =>
    simp only [record,route,Transcript.trace,List.map_cons,List.cons.injEq]
    constructor
    · rintro ⟨a,b⟩ q m
      rcases List.mem_cons.mp m with rfl|l
      · exact a
      rw [← a] at b
      exact (ih _).mp b q l
    intro h
    have a := h w (by simp)
    refine ⟨a,?_⟩
    rw [← a]
    exact (ih _).mpr fun x m => h x (List.mem_cons_of_mem w m)

theorem sameRoute (a : record f tree s=record f tree t) :
    route f tree s=route f tree t := by
  induction tree with
  | stop => rfl
  | ask w next ih =>
    simp only [record,route,Transcript.trace,List.map_cons,List.cons.injEq] at a
    obtain ⟨h,b⟩ := a
    simp only [route,Transcript.trace]
    rw [← h] at b ⊢
    exact congrArg (List.cons w) (ih _ b)

def collect : List Word → (List R → Script R) → Script R
  | [],k => k []
  | q::qs,k => .ask q (fun r => collect qs (fun rs => k (r::rs)))

theorem collectRoute (ws : List Word) (k : List R → Script R) :
    route f (collect ws k) s=ws ++ route f (k (ws.map (f s))) s := by
  induction ws generalizing k with
  | nil => rfl
  | cons w ws ih =>
    exact congrArg (List.cons w) (ih (fun rs => k (f s w::rs)))

def fixed (ws : List Word) : Script R := collect ws (fun _ => .stop ())

theorem fixedRoute : route f (fixed ws) s=ws := by
  rw [fixed,collectRoute]
  simp [route,Transcript.trace]

theorem fixedRecord : record f (fixed ws) s=ws.map (f s) := by
  rw [record,fixedRoute]

#print axioms path
#print axioms sameRoute
#print axioms collectRoute
#print axioms fixedRoute
#print axioms fixedRecord
end HistoryAdaptiveSample
end Envelope
