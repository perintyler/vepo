import ViewJointMiddle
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
theorem antisymm (a : Below s z) (b : Below z s) : s=z :=
  funext fun i => Bool.eq_iff_iff.mpr ⟨a i,b i⟩

theorem upperUnique (p : UpperClass z w) (q : UpperClass s w) : z=s := by
  have h (x) := (p x).symm.trans (q x)
  apply antisymm
  · exact Classical.byContradiction fun d => ((h z).mpr d) (fun _ a => a)
  exact Classical.byContradiction fun d => ((h s).mp d) (fun _ a => a)

theorem middleUnique (a : Large z) (b : Large s)
    (p : MiddleClass z w) (q : MiddleClass s w) : z=s := by
  obtain ⟨i,_,_,l,_⟩ := a
  obtain ⟨j,_,_,m,_⟩ := b
  have h (x) := (p i x).symm.trans (q i x)
  apply antisymm
  · exact Classical.byContradiction fun d => ((h s).mp ⟨⟨j,m⟩,d⟩).2 (fun _ e => e)
  exact Classical.byContradiction fun d => ((h z).mpr ⟨⟨i,l⟩,d⟩).2 (fun _ e => e)

theorem incompatible (a : Small z) (p : UpperClass z w) (q : MiddleClass s w) : False := by
  obtain ⟨i,l⟩ := a
  have h := (p (point i)).mpr fun r => Bool.false_ne_true
    (l.symm.trans (r i (by simp [point])))
  exact ((q i _).mp h.symm).2 (fun _ _ => rfl)

def Has (d : Bool × Pattern n) (w : Word) :=
  if d.1 then Large d.2 ∧ MiddleClass d.2 w else Small d.2 ∧ UpperClass d.2 w

theorem unique {a b : Bool × Pattern n} (p : Has a w) (q : Has b w) : a=b := by
  rcases a with ⟨_ | _,x⟩ <;> rcases b with ⟨_ | _,y⟩ <;> simp [Has] at *
  · exact upperUnique p.2 q.2
  · exact (incompatible p.1 p.2 q.2).elim
  · exact (incompatible q.1 q.2 p.2).elim
  exact middleUnique p.1 q.1 p.2 q.2

def minor (z : Pattern n) := (List.finRange n).any fun i => !z i
def major (z : Pattern n) :=
  (List.finRange n).any fun i => (List.finRange n).any fun j =>
    decide (i≠j) && z i && z j

theorem minorIff : minor z=true ↔ Small z := by simp [minor,Small]
theorem majorIff : major z=true ↔ Large z := by simp [major,Large,and_assoc]

def labels (n : Nat) :=
  ((cube n).filter minor).map (Prod.mk false) ++ ((cube n).filter major).map (Prod.mk true)

theorem labelsOnce (n : Nat) : (labels n).Nodup := by
  have h := HistoryBranchAugment.once n
  rw [labels,List.nodup_append]
  refine ⟨(h.filter _).map _ (fun _ _ d e => d (Prod.mk.inj e).2),
    (h.filter _).map _ (fun _ _ d e => d (Prod.mk.inj e).2),?_⟩
  intro a b c
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp b
  intro t
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp t
  simp

#print axioms antisymm
#print axioms upperUnique
#print axioms middleUnique
#print axioms incompatible
#print axioms unique
#print axioms minorIff
#print axioms majorIff
#print axioms labelsOnce
end HistoryJointLower
end Envelope
