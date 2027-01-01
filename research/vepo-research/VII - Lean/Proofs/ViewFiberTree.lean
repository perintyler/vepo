import ViewFiberNear
namespace Envelope
namespace HistoryAdaptiveFiber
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
variable [DecidableEq R]

def refineTree (f : Pattern n → Word → R) (ws : List Word) (s : Pattern n)
    (tail : Script R) :=
  collect ws (fun a => if a=ws.map (f s) then .stop () else tail)

theorem routes (f : Pattern n → Word → R) (ws : List Word) (s u : Pattern n)
    (tail : Script R) :
    route f (refineTree f ws s tail) u=ws ++
      (if ws.map (f u)=ws.map (f s) then [] else route f tail u) := by
  rw [refineTree,collectRoute]
  split <;> rfl

theorem legal (o : LegalList n ws) (h : HistoryAdaptiveSample.Legal f tree) :
    HistoryAdaptiveSample.Legal f (refineTree f ws s tree) := by
  intro x w m
  rw [routes] at m
  rcases List.mem_append.mp m with l|l
  · exact o w l
  split at l
  · contradiction
  exact h x w l

theorem cut (a : Coarsens (record f tree) id) :
    record f (refineTree f ws s tree) u=record f (refineTree f ws s tree) v ↔
      u=v ∨ (EqualOn f s u ws ∧ EqualOn f s v ws) := by
  rw [HistoryAdaptiveSample.path,routes]
  constructor
  · intro e
    split at e
    · next l =>
      right
      have b : EqualOn f s u ws := List.map_inj_left.mp l.symm
      exact ⟨b,fun w m => (b w m).trans (e w (List.mem_append_left _ m))⟩
    left
    exact a u v (HistoryAdaptiveSample.path.mpr (fun w m => e w (List.mem_append_right _ m)))
  rintro (rfl|⟨l,r⟩)
  · exact fun _ _ => rfl
  rw [ite_eq_left (List.map_inj_left.mpr l).symm,List.append_nil]
  exact fun w m => (l w m).symm.trans (r w m)

theorem sole (r : Reads f) (p : Two f s t) : IsolatesPair f s t := by
  obtain ⟨_,ws,o,b⟩ := p
  obtain ⟨tree,l,a⟩ := HistoryAdaptiveSample.injective r
  refine ⟨refineTree f ws s tree,legal o l,?_⟩
  intro x y
  rw [cut a,b,b,Ends]
  grind

theorem family (r : Reads f) : Family f (Two f) :=
  ⟨r,fun _ _ h => h.1,fun _ _ h => sole r h,
    fun _ _ _ o d e => refineClass r o d e⟩

#print axioms routes
#print axioms legal
#print axioms cut
#print axioms sole
#print axioms family
end HistoryAdaptiveFiber
end Envelope
