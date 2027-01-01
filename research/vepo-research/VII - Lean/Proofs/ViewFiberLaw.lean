import ViewFiberTree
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
def Apart (f : Pattern n → Word → R) (s t : Pattern n) :=
  ∀ z, z≠s → z≠t → ∃ w, Over (HistoryBranchClass.allowed n) w ∧
    f s w=f t w ∧ f s w≠f z w

theorem collectWords (a : Apart f s t) (l : List (Pattern n)) :
    ∃ ws, LegalList n ws ∧ EqualOn f s t ws ∧
      ∀ z∈l, EqualOn f s z ws → z=s ∨ z=t := by
  induction l with
  | nil => exact ⟨[],by simp [LegalList],by simp [EqualOn],by simp⟩
  | cons x l ih =>
    obtain ⟨ws,o,b,r⟩ := ih
    by_cases d : x=s ∨ x=t
    · exact ⟨ws,o,b,fun z m e => (List.mem_cons.mp m).elim
        (fun p => p.symm ▸ d) (fun p => r z p e)⟩
    obtain ⟨w,p,u,v⟩ := a x (fun h => d (.inl h)) (fun h => d (.inr h))
    refine ⟨w::ws,?_,?_,?_⟩
    · intro q m
      rcases List.mem_cons.mp m with rfl|m
      · exact p
      exact o q m
    · intro q m
      rcases List.mem_cons.mp m with rfl|m
      · exact u
      exact b q m
    intro z m e
    rcases List.mem_cons.mp m with rfl|m
    · exact (v (e _ (by simp))).elim
    exact r z m (fun q h => e q (List.mem_cons_of_mem _ h))

theorem test : Two f s t ↔ s≠t ∧ Apart f s t := by
  constructor
  · rintro ⟨d,ws,o,l⟩
    refine ⟨d,fun z a b => ?_⟩
    apply Classical.byContradiction
    intro h
    have v : EqualOn f s z ws := fun w m => Classical.byContradiction fun e =>
      h ⟨w,o w m,(l t).mpr (.inr rfl) w m,e⟩
    exact ((l z).mp v).elim a b
  rintro ⟨d,h⟩
  obtain ⟨ws,o,b,r⟩ := collectWords h (cube n)
  refine ⟨d,ws,o,fun z => ⟨r z (HistoryBranchMask.listed z),?_⟩⟩
  rintro (rfl|rfl)
  · exact fun _ _ => rfl
  exact b

variable [DecidableEq R] [DecidableEq J]

theorem law (r : Reads f) :
    Against E rev limited xs ok f ↔
      Contains xs ok ∧ (Need rev ok → Endpoints xs (exempt limited ok) (Two f)) :=
  HistoryAdaptiveSample.law (family r)

theorem changes (r : Reads f) :
    Change E limited xs ok f ↔ Against U false limited xs ok f :=
  HistoryAdaptiveSample.changes (family r)

theorem direction (r : Reads f) (a : Reads g') :
    Cross E limited xs ok f g' ↔
      Against E false limited xs ok f ∧ Against E true limited xs ok g' :=
  HistoryAdaptiveReduced.direction (family r) (family a)

#print axioms collectWords
#print axioms test
#print axioms law
#print axioms changes
#print axioms direction
end HistoryAdaptiveFiber
end Envelope
