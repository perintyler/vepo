import ViewPairBase
namespace Envelope
namespace HistoryMenuPair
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
def Loaded (xs : List (Pattern n)) (key : Pattern n → K) :=
  ∀ s t, key s=key t → s≠t → s∈xs

theorem liftImplication (a : Loaded xs key) (h : OnSample xs key second) :
    Coarsens key second := by
  intro x y e
  by_cases d : x=y
  · exact congrArg second d
  exact h x (a _ _ e d) y (a _ _ e.symm (Ne.symm d)) e

theorem loadAll (c : Channel f) (p : Represents f F) (o : LegalList n ws)
    (a : ∀ s t, Required s t → EqualOn f s t ws → s∈xs) : Loaded xs (F ws) := by
  intro x y e d
  apply Classical.byContradiction
  intro z
  have b : Identifies f x ws := by
    apply HistoryBranchLocal.sufficient c.chain (A:=Required x) (fun _ => id) ws o
    exact fun t r u => False.elim (z (a x t r u))
  exact d (b y ((p ws o x y).mpr e)).symm

theorem ineligible (a : Identified ok key) (r : Required s t)
    (e : key s=key t) : ok s=false ∧ ok t=false :=
  ⟨Bool.eq_false_iff.mpr fun m => HistoryBranchLocal.ne r (a s m t e),
    Bool.eq_false_iff.mpr fun m => HistoryBranchLocal.ne r (a t m s e.symm).symm⟩

theorem rawLoad (o : LegalList n ws) (a : Identified ok (Raw n ws))
    (h : Endpoints xs ok (Pair false)) : Loaded xs (Raw n ws) := by
  apply loadAll (rawChannel n) rawRep o
  intro x y r e
  obtain ⟨u,v⟩ := ineligible a r ((rawRep ws o x y).mp e)
  exact (h x y u v ⟨r,by simp⟩).1

theorem jointLoad (o : LegalList n ws) (a : Identified ok (Joint n ws))
    (h : Endpoints xs ok (Pair true)) (z : ∃ x, ok x=true) : Loaded xs (Joint n ws) := by
  apply loadAll (jointChannel n) jointRep o
  intro x y r e
  obtain ⟨u,v⟩ := ineligible a r ((jointRep ws o x y).mp e)
  exact (h x y u v ⟨r,fun _ => aboveOnly o a z r e⟩).1

#print axioms liftImplication
#print axioms loadAll
#print axioms ineligible
#print axioms rawLoad
#print axioms jointLoad
end HistoryMenuPair
end Envelope
