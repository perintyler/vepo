import ViewJointBasisGraph
namespace Envelope
namespace HistoryCanonical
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
def Proper (obs : Pattern n → Word → Bool) (w : Word) :=
  ∃ x y, obs x w≠obs y w

def Shape (obs : Pattern n → Word → Bool) (w : Word) :=
  ∃ z b, ∀ x, obs z w=obs x w ↔ Cone z b x

theorem orient (a : Falling obs) (o : Over (HistoryBranchClass.allowed n) w)
    (d : obs (fun _ => !b') w≠obs z w) : obs (fun _ => !b') w=b' := by
  apply Classical.byContradiction
  intro p
  apply avoid a o d
  intro i _
  cases b' <;> simp_all

theorem forced (a : Falling obs) (o : Over (HistoryBranchClass.allowed n) w)
    (g : Shape obs w) (h : Proper obs w) (c : HistoryClassBasis.Complete obs pool) :
    ∃ v∈pool, ∀ x, obs x w=obs x v := by
  obtain ⟨z,b,e⟩ := g
  let s : Pattern n := fun _ => !b
  have d : obs s w≠obs z w := by
    intro p
    have u := (e s).mp p.symm
    have t (x) : Cone z b x := by
      intro i m
      have y := u i m
      simp [s] at y
    obtain ⟨x,y,q⟩ := h
    exact q (((e x).mpr (t x)).symm.trans ((e y).mpr (t y)))
  obtain ⟨v,m,j,k⟩ := c.2 w o s z d
  have r : obs s w=b := orient (b':=b) a o d
  have u : obs s v=b := orient (b':=b) a (c.1 v m) j
  have l : obs z w=obs z v := by cases b <;> simp_all
  refine ⟨v,m,fun x => ?_⟩
  by_cases y : obs z w=obs x w
  · have t := (e x).mp y
    have p : obs z v=obs x v := by
      apply Classical.byContradiction
      intro q
      have f : obs x v=b := by cases b <;> simp_all
      apply avoid a (c.1 v m) (Ne.symm q)
      rwa [f]
    exact y.symm.trans (l.trans p)
  have p : obs s w=obs x w := by
    cases f : obs z w <;> simp [f] at y d <;> exact d.trans y.symm
  exact p.symm.trans ((r.trans u.symm).trans (k x (by simpa [EqualOn] using p)))

#print axioms orient
#print axioms forced
end HistoryCanonical
end Envelope
