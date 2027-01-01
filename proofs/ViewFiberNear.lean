import ViewFiberBase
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
theorem separates (d : s≠t) :
    ∃ i, (u i=s i ∧ u i≠t i) ∨ (u i=t i ∧ u i≠s i) := by
  apply Classical.byContradiction
  intro h
  apply d
  funext i
  have a := fun (b : (u i=s i ∧ u i≠t i) ∨ (u i=t i ∧ u i≠s i)) => h ⟨i,b⟩
  cases p : s i <;> cases q : t i <;> cases b : u i <;> simp_all

theorem refineClass (r : Reads f) (o : LegalList n ws) (d : s≠t) (e : EqualOn f s t ws) :
    ∃ y, Two f s y ∧ EqualOn f s y ws := by
  have h : ∃ v, Extends f s ws v := ⟨ws,o,fun _ m => m,t,d,e⟩
  obtain ⟨l,⟨a,b,y,z,c⟩,k⟩ := least (size f s) h
  have step (x : Pattern n) (p : s≠x) (q : EqualOn f s x l)
      (i : Fin n) (g : s i=x i) : Extends f s ws (pairWord i :: l) := by
    refine ⟨?_,fun _ m => List.mem_cons_of_mem _ (b m),x,p,?_⟩
    · intro w m
      rcases List.mem_cons.mp m with rfl|v
      · exact allowedPair i
      exact a w v
    intro w m
    rcases List.mem_cons.mp m with rfl|v
    · exact (r _ _ _).mpr g
    exact q w v
  refine ⟨y,⟨z,l,a,fun x => ?_⟩,fun w m => c w (b m)⟩
  constructor
  · intro q
    by_cases p : x=s
    · exact .inl p
    right
    apply Classical.byContradiction
    intro u
    obtain ⟨i,v|v⟩ := separates (u:=s) u
    · have l' := k _ (step x (Ne.symm p) q i v.1)
      exact Nat.not_le_of_lt (smaller c (fun h => v.2 ((r _ _ _).mp h))) l'
    have l' := k _ (step y z c i v.1)
    exact Nat.not_le_of_lt (smaller q (fun h => v.2 ((r _ _ _).mp h))) l'
  rintro (rfl|rfl)
  · exact fun _ _ => rfl
  exact c

#print axioms separates
#print axioms refineClass
end HistoryAdaptiveFiber
end Envelope
