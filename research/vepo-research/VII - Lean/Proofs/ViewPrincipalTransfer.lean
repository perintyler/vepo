import ViewPrincipalRaw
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
theorem reads (a : Match f g') (b : Reads f) : Reads g' :=
  fun x y i => (a _ (allowedPair i) x y).symm.trans (b x y i)

variable [DecidableEq R] [DecidableEq J]
theorem keysEq (a : Match f g') (o : LegalList n pool) :
    HistoryFiniteComparison.keys limited ok f pool=HistoryFiniteComparison.keys limited ok g' pool := by
  have p (s : Pattern n) (l : List Word) (m : l∈selections pool) :
      pinKey f s l=pinKey g' s l := by
    funext x
    have e : l.all (fun w => decide (f s w=f x w))=l.all (fun w => decide (g' s w=g' x w)) := by
      rw [Bool.eq_iff_iff,List.all_eq_true,List.all_eq_true]
      simp only [decide_eq_true_eq]
      exact ⟨fun h w b => (a w (o w (HistoryFiniteComparison.subset m b)) s x).mp (h w b),
        fun h w b => (a w (o w (HistoryFiniteComparison.subset m b)) s x).mpr (h w b)⟩
    simp only [pinKey,e]
  unfold HistoryFiniteComparison.keys
  congr 1
  apply congrArg (fun h => (cube n).flatMap h)
  funext s
  exact List.map_congr_left (p s)

variable {Y Z : Type} {src : Pattern n → Word → Y} {dst : Pattern n → Word → Z}
variable [DecidableEq Y] [DecidableEq Z]

theorem bridge (a : Match f src) (b : Match g' dst) (p : Reads f) (q : Reads g')
    (r : HistoryClassBasis.Complete f pool) (t : HistoryClassBasis.Complete g' ref) :
    validate limited xs ok f pool g' ref=true ↔ Cross E limited xs ok src dst := by
  rw [← HistoryFiniteComparison.law (injective (reads a p)) (injective (reads b q))
    (change a r) (change b t)]
  unfold validate
  rw [keysEq a r.1,keysEq b t.1]

omit [DecidableEq R] in
theorem selfMatch (f : Pattern n → Word → R) : Match f f :=
  fun _ _ _ _ => Iff.rfl

#print axioms reads
#print axioms keysEq
#print axioms bridge
#print axioms selfMatch
end HistoryPrincipal
end Envelope
