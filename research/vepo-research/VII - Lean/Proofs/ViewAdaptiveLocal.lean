import ViewAdaptiveIsolate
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

variable {rel : Pattern n → Pattern n → Prop}
structure Family (f : Pattern n → Word → R) (rel : Pattern n → Pattern n → Prop) : Prop where
  reads : Reads f
  distinct : ∀ x y, rel x y → x≠y
  sole : ∀ x y, rel x y → IsolatesPair f x y
  near : ∀ x y ws, LegalList n ws → x≠y → EqualOn f x y ws →
    ∃ z, rel x z ∧ EqualOn f x z ws

def Allowed (limited : Bool) (ok : Pattern n → Bool) (f : Pattern n → Word → R)
    (tree : Script R) :=
  Legal f tree ∧ Identified (exempt limited ok) (record f tree)

def Detect (xs : List (Pattern n)) (limited : Bool) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) :=
  ∀ tree, Allowed limited ok f tree → Detects xs (record f tree)

theorem available (r : Reads f) :
    ∃ tree, Allowed limited ok f tree ∧ Coarsens (record f tree) id := by
  obtain ⟨tree,o,h⟩ := injective r
  exact ⟨tree,⟨o,fun x _ y e => (h x y e).symm⟩,h⟩

theorem loaded (r : Family f rel) (h : Endpoints xs (exempt limited ok) rel)
    (l : Allowed limited ok f tree) : Loaded xs (record f tree) := by
  intro x y e d
  obtain ⟨z,b,c⟩ := r.near _ _ _ (l.1 x) d (path.mp e)
  have a := path.mpr c
  have p := r.distinct _ _ b
  exact (h x z (Bool.eq_false_iff.mpr fun m => p (l.2 x m z a).symm)
    (Bool.eq_false_iff.mpr fun m => p (l.2 z m x a.symm)) b).1

theorem exactEdges (r : Family f rel) :
    Detect xs limited ok f ↔ Endpoints xs (exempt limited ok) rel := by
  constructor
  · intro h x y u v b
    obtain ⟨t,o,p⟩ := r.sole _ _ b
    have a : Allowed limited ok f t := by
      refine ⟨o,?_⟩
      intro i m j e
      rcases (p i j).mp e with z|⟨z,_⟩|⟨z,_⟩
      · exact z.symm
      · simp [z,u] at m
      simp [z,v] at m
    apply Classical.byContradiction
    intro z
    have g : Distinguishes xs (record f t) := by
      intro i m j l e
      rcases (p i j).mp e with q|⟨rfl,rfl⟩|⟨rfl,rfl⟩
      · exact q
      · exact (z ⟨m,l⟩).elim
      exact (z ⟨l,m⟩).elim
    exact r.distinct x y b (h t a g x y ((p x y).mpr (.inr (.inl ⟨rfl,rfl⟩))))
  exact fun h _ o => liftImplication (loaded r h o)

#print axioms available
#print axioms loaded
#print axioms exactEdges
end HistoryAdaptiveSample
end Envelope
