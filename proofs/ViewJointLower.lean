import ViewCanonicalGraph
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
def Small (z : Pattern n) := ∃ i, z i=false
def Large (z : Pattern n) := ∃ i j, i≠j ∧ z i=true ∧ z j=true
def Nonzero (z : Pattern n) := ∃ i, z i=true

def UpperClass (z : Pattern n) (w : Word) :=
  ∀ x, bothBits (peak n) w=bothBits x w ↔ ¬Below x z

def MiddleClass (z : Pattern n) (w : Word) :=
  ∀ i : Fin n, ∀ x, bothBits (point i) w=bothBits x w ↔ Nonzero x ∧ ¬Below z x

theorem convex (o : Over (HistoryBranchClass.allowed n) w) (a : Below s t)
    (b : Below t u) (e : bothBits s w=bothBits u w) : bothBits s w=bothBits t w :=
  (jointSame o).mp ((jointChannel n).chain _ o _ _ _ a b ((jointSame o).mpr e))

theorem belowIff : Cone z false s ↔ Below s z := by
  unfold Cone Below
  grind

theorem upper (c : HistoryClassBasis.Complete (n:=n) bothBits pool) (h : Small z) :
    ∃ w∈pool, UpperClass z w := by
  let g := fun i => !z i
  have o : Over (HistoryBranchClass.allowed n) (simple g) := HistoryBranchTest.permitted _ _
  obtain ⟨i,p⟩ := h
  have b := HistoryBranchJoint.dirty (show peak n i=true from rfl)
    (show g i=true by simp [g,p])
  have l : clean z g=true := (complementCone z z).mpr (fun _ e => e)
  obtain ⟨w,m,d,r⟩ := c.2 _ o (peak n) z (by rw [Ne,simpleEq,b,l];simp)
  refine ⟨w,m,fun x => ⟨fun e a => d (e.trans (convex (c.1 w m) a (fun _ _ => rfl) e.symm)),?_⟩⟩
  intro a
  apply r
  intro y u
  rw [List.mem_singleton.mp u,simpleEq,b]
  exact (Bool.eq_false_iff.mpr fun t => a (belowIff.mp ((complementCone x z).mp t))).symm

#print axioms convex
#print axioms belowIff
#print axioms upper
end HistoryJointLower
end Envelope
