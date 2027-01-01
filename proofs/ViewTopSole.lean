import ViewTopMenu
namespace Envelope
namespace HistoryTopMenu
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
theorem distinct (i : Fin n) : peak n≠dropBit i := Ne.symm (flipNe _ _)

theorem isolated (i : Fin n) : Sole answers (peak n) (dropBit i) := by
  let l := HistoryBranchSupport.sparse (peak n) i
  obtain ⟨o,b⟩ := wordList l
  have c : profile l (dropBit i)=profile l (peak n) := by
    apply List.map_inj_left.mpr
    intro g m
    exact Classical.byContradiction fun r =>
      HistoryBranchSupport.missed (peak n) i ⟨g,m,HistoryBranchPool.required r⟩
  refine ⟨_,o,?_⟩
  intro x y
  rw [HistoryBranchHierarchy.equal o,b]
  constructor
  · intro e
    by_cases d : x=y
    · exact .inl d
    have a := classify (HistoryBranchSupport.contains e d)
    have z := classify (HistoryBranchSupport.contains e.symm (Ne.symm d))
    unfold Ends
    grind
  rintro (rfl|⟨rfl,rfl⟩|⟨rfl,rfl⟩)
  · rfl
  · exact c.symm
  exact c

def Edges (xs : List (Pattern n)) (ok : Pattern n → Bool) :=
  ∀ i, ok (peak n)=false → ok (dropBit i)=false → peak n∈xs ∧ dropBit i∈xs

theorem restricted : DetectAll xs ok (Reduced n) ↔ Edges xs ok := by
  constructor
  · exact fun h i u v => force represents h (isolated i) (distinct i) u v
  intro h ws _ a b
  apply peakTest.mpr
  intro i e
  cases u : ok (peak n)
  · cases v : ok (dropBit i)
    · obtain ⟨m,l⟩ := h i u v
      exact distinct i (b _ m _ l e.symm)
    exact distinct i (a _ v _ e)
  exact distinct i (a _ u _ e.symm).symm

theorem unrestricted :
    AllCollisions xs (Reduced n) ↔ Edges xs (fun _ => false) := by
  constructor
  · exact fun h i _ _ => forced represents h (isolated i) (distinct i)
  exact fun h ws o => (restricted.mpr h) ws o (by simp [Identified])

#print axioms distinct
#print axioms isolated
#print axioms restricted
#print axioms unrestricted
end HistoryTopMenu
end Envelope
