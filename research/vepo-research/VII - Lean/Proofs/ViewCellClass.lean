import ViewCaptureStrict
namespace Envelope
namespace HistoryAdaptiveCell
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
def Rich (f : Pattern n → Word → R) :=
  ∃ tree, HistoryAdaptiveSample.Legal f tree ∧ Coarsens (record f tree) id

def Cell (f : Pattern n → Word → R) (ws : List Word) (s : Pattern n) (ok : Pattern n → Bool) :=
  LegalList n ws ∧ (∃ t, s≠t ∧ EqualOn f s t ws) ∧
    ∀ t, EqualOn f s t ws → ok t=false

def Twice (xs : List (Pattern n)) (f : Pattern n → Word → R) (ws : List Word) (s : Pattern n) :=
  ∃ x∈xs, ∃ y∈xs, x≠y ∧ EqualOn f s x ws ∧ EqualOn f s y ws

def Covers (xs : List (Pattern n)) (f : Pattern n → Word → R) (ok : Pattern n → Bool) :=
  ∀ ws s, Cell f ws s ok → Twice xs f ws s

theorem cellOf (a : HistoryAdaptiveSample.Allowed limited ok f tree)
    (d : s≠t) (e : record f tree s=record f tree t) :
    Cell f (route f tree s) s (exempt limited ok) := by
  refine ⟨a.1 s,⟨t,d,HistoryAdaptiveSample.path.mp e⟩,?_⟩
  intro x m
  have p := HistoryAdaptiveSample.path.mpr m
  apply Bool.eq_false_iff.mpr
  intro z
  exact d ((a.2 x z s p.symm).trans (a.2 x z t (p.symm.trans e)).symm)

theorem sufficient (h : Covers xs f (exempt limited ok)) :
    Detect xs limited ok f := by
  intro tree a b x y e
  apply Classical.byContradiction
  intro d
  obtain ⟨u,m,v,l,p,q,r⟩ := h _ _ (cellOf a d e)
  exact p (b u m v l ((HistoryAdaptiveSample.path.mpr q).symm.trans
    (HistoryAdaptiveSample.path.mpr r)))

variable [DecidableEq R]

theorem detection (r : Rich f) :
    Detect xs limited ok f ↔ Covers xs f (exempt limited ok) := by
  refine ⟨fun h ws s a => ?_,sufficient⟩
  obtain ⟨tree,o,i⟩ := r
  obtain ⟨l,⟨t,d,e⟩,v⟩ := a
  have p : HistoryAdaptiveSample.Allowed limited ok f (refineTree f ws s tree) := by
    refine ⟨HistoryAdaptiveFiber.legal l o,?_⟩
    intro x m y b
    rcases (cut i).mp b with z|⟨z,_⟩
    · exact z.symm
    rw [v x z] at m
    contradiction
  apply Classical.byContradiction
  intro z
  have b : Distinguishes xs (record f (refineTree f ws s tree)) := by
    intro x m y u j
    rcases (cut i).mp j with c|⟨c,w⟩
    · exact c
    exact Classical.byContradiction fun ne => z ⟨x,m,y,u,ne,c,w⟩
  exact d (h _ p b s t ((cut i).mpr (.inr ⟨fun _ _ => rfl,e⟩)))

#print axioms cellOf
#print axioms sufficient
#print axioms detection
end HistoryAdaptiveCell
end Envelope
