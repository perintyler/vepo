import ViewJointLower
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
theorem properPoint (h : Large z) (k : Fin n) : ¬Below z (point k) := by
  obtain ⟨i,j,d,p,b⟩ := h
  intro a
  have l := a i p
  have r := a j b
  simp [point] at l r
  exact d (l.trans r.symm)

theorem nonzeroPoint (i : Fin n) : Nonzero (point i) := ⟨i,by simp [point]⟩

theorem nonzeroPad (m : positive z≠[]) (p : Nonzero s) :
    reducedBit s (padded z)=false := by
  obtain ⟨i,b⟩ := p
  exact padDirty (w:=simple (peak n)) m (by
    rw [reducedBit,simpleSupport]
    exact HistoryBranchJoint.dirty b rfl)

theorem middle (c : HistoryClassBasis.Complete (n:=n) bothBits pool) (h : Large z) :
    ∃ w∈pool, MiddleClass z w := by
  obtain ⟨i,_,_,p,_⟩ := id h
  have u : positive z≠[] := List.ne_nil_of_mem (show i∈positive z by simp [positive,p])
  have o : Over (HistoryBranchClass.allowed n) (padded z) := HistoryBranchTest.permitted _ _
  have b := (padRaw (point i) z u).mpr (properPoint h i)
  have q : bothBits (point i) (padded z)≠bothBits z (padded z) :=
    fun l => (padRaw z z u).mp ((congrArg Prod.fst l).symm.trans b) (fun _ a => a)
  obtain ⟨w,m,d,r⟩ := c.2 _ o (point i) z q
  have keep (x : Pattern n) (a : Nonzero x) (v : ¬Below z x) :
      bothBits (point i) w=bothBits x w := by
    apply r
    intro y l
    rw [List.mem_singleton.mp l]
    exact Prod.ext (b.trans ((padRaw x z u).mpr v).symm)
      ((nonzeroPad u (nonzeroPoint i)).trans (nonzeroPad u a).symm)
  have pts (k : Fin n) := keep _ (nonzeroPoint k) (properPoint h k)
  have non (x : Pattern n) (e : bothBits (point i) w=bothBits x w) : Nonzero x := by
    apply Classical.byContradiction
    intro y
    have l : reducedBit x w=true := (zeros _ _).mpr (fun j _ =>
      Bool.eq_false_iff.mpr fun a => y ⟨j,a⟩)
    have a : reducedBit (point i) w=true := (congrArg Prod.snd e).trans l
    have t : reducedBit z w=true := by
      apply (zeros _ _).mpr
      intro j v
      have g : clean (point j) (extract n w)=true := (congrArg Prod.snd (pts j)).symm.trans a
      have f := (zeros _ _).mp g j v
      simp [point] at f
    exact d (Prod.ext (cleanRaw a t) (a.trans t.symm))
  refine ⟨w,m,fun k x => ?_⟩
  rw [← pts k]
  exact ⟨fun e => ⟨non x e,fun l => d (convex (c.1 _ m)
    (by intro j a; simp [point] at a; exact a.symm ▸ p) l e)⟩,
    fun e => keep _ e.1 e.2⟩

#print axioms properPoint
#print axioms nonzeroPoint
#print axioms nonzeroPad
#print axioms middle
end HistoryJointLower
end Envelope
