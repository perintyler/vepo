import ViewAdaptiveBranch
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
variable [DecidableEq R]

theorem glued (r : Reads f) (s : Pattern n) (i : Fin n) :
    record f (branch f s i) s=record f (branch f s i) (toggled s i) := by
  rw [path,routes]
  simp only [ite_true,List.append_nil]
  exact (skip r).mpr fun j d => by simp [toggled,d]

theorem branchLaw (r : Reads f) :
    record f (branch f s i) u=record f (branch f s i) v ↔
      u=v ∨ Ends s (toggled s i) u v := by
  constructor
  · intro h
    have e := path.mp h
    rw [routes] at e
    have o : EqualOn f u v (skipBit i) :=
      fun w m => e w (List.mem_append_left _ m)
    have a := (skip r).mp o
    split at e
    · next z =>
      have p := (skip (i:=i) (u:=u) (v:=s) r).mp (List.map_inj_left.mp z)
      have l (x : Pattern n) (b : ∀ j, j≠i → x j=s j) : x=s ∨ x=toggled s i := by
        by_cases d : s=x
        · exact .inl d.symm
        exact .inr (flipOnly (fun j m => (b j m).symm) d)
      have b := l u p
      have c := l v (fun j m => (a j m).symm.trans (p j m))
      unfold Ends
      grind
    left
    funext j
    by_cases d : j=i
    · subst j
      exact (r _ _ i).mp (e _ (by simp))
    exact a j d
  rintro (rfl|⟨rfl,rfl⟩|⟨rfl,rfl⟩)
  · rfl
  · exact glued r _ _
  exact (glued r _ _).symm

theorem isolate (r : Reads f) (s : Pattern n) (i : Fin n) :
    IsolatesPair f s (toggled s i) :=
  ⟨_,branchSafe f s i,fun _ _ => branchLaw r⟩

omit [DecidableEq R] in
theorem injective (r : Reads f) :
    ∃ tree, Legal f tree ∧ Coarsens (record f tree) id := by
  refine ⟨fixed ((List.finRange n).map pairWord),?_,?_⟩
  · intro x w p
    rw [fixedRoute] at p
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp p
    exact allowedPair _
  intro x y e
  rw [path,fixedRoute] at e
  funext i
  exact (r x y i).mp (e _ (List.mem_map.mpr ⟨i,List.mem_finRange _,rfl⟩))

#print axioms glued
#print axioms branchLaw
#print axioms isolate
#print axioms injective
end HistoryAdaptiveSample
end Envelope
