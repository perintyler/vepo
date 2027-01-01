import ViewMaximalDecision
namespace Envelope
namespace HistoryPrincipal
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
def Match (f : Pattern n → Word → R) (g : Pattern n → Word → J) :=
  ∀ w, Over (HistoryBranchClass.allowed n) w → HistoryAdaptiveStatic.Same (fun s => f s w) (fun s => g s w)

theorem change (m : Match f g') (a : HistoryClassBasis.Complete f pool) :
    HistoryClassBasis.Complete g' pool := by
  refine ⟨a.1,fun w o s z d => ?_⟩
  obtain ⟨v,l,b,h⟩ := a.2 w o s z (fun e => d ((m w o s z).mp e))
  refine ⟨v,l,fun e => b ((m v (a.1 v l) s z).mpr e),fun x p => ?_⟩
  exact (m v (a.1 v l) s x).mp (h x (by simpa [EqualOn] using (m w o s x).mpr (p w (by simp))))

def Cone (z : Pattern n) (b : Bool) (x : Pattern n) := ∀ i, z i=b → x i=b

def Principal (obs : Pattern n → Word → Bool) (pool : List Word) :=
  ∀ z b s, ¬Cone z b s → ∃ v∈pool, ∀ x, obs z v=obs x v ↔ Cone z b x

def Falling (obs : Pattern n → Word → Bool) :=
  ∀ w, Over (HistoryBranchClass.allowed n) w → ∀ x y, Below x y → obs y w=true → obs x w=true

theorem avoid (a : Falling obs) (o : Over (HistoryBranchClass.allowed n) w)
    (d : obs s w≠obs z w) : ¬Cone z (obs s w) s := by
  intro h
  cases e : obs s w
  · rw [e] at h
    have u : Below s z := fun i p => by
      cases l : z i
      · exact (Bool.false_ne_true ((h i l).symm.trans p)).elim
      rfl
    have b : obs z w=true := by grind
    exact Bool.false_ne_true (e.symm.trans (a w o s z u b))
  rw [e] at h
  exact d (e.trans (a w o z s h e).symm)

theorem complete (o : LegalList n pool) (a : Falling obs) (b : Principal obs pool) :
    HistoryClassBasis.Complete obs pool := by
  refine ⟨o,fun w p s z d => ?_⟩
  obtain ⟨v,m,h⟩ := b z _ s (avoid a p d)
  have j : obs s v≠obs z v := fun e => avoid a p d ((h s).mp e.symm)
  refine ⟨v,m,j,fun x l => ?_⟩
  have e := l w (by simp)
  have t : obs x v≠obs z v := by
    intro q
    have u := (h x).mp q.symm
    rw [e] at u
    exact avoid a p (fun r => d (e.trans r)) u
  cases k : obs z v <;> simp [k] at j t <;> exact j.trans t.symm

#print axioms change
#print axioms avoid
#print axioms complete
end HistoryPrincipal
end Envelope
