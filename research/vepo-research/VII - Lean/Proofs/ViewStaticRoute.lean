import ViewStaticKey
namespace Envelope
namespace HistoryAdaptiveStatic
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

theorem center (h : Thin key) : ∃ s, Pins key key s := by
  by_cases a : ∃ x y, x≠y ∧ key x=key y
  · obtain ⟨s,t,d,e⟩ := a
    refine ⟨s,fun u v => ⟨fun p => ?_,?_⟩⟩
    · by_cases b : u=v
      · exact .inl b
      have c := h s t u v d b e p
      exact .inr ⟨c,c.trans p⟩
    rintro (rfl|⟨b,c⟩)
    · rfl
    exact b.symm.trans c
  refine ⟨HistoryBranchEdge.zero n,fun u v => ⟨fun p => .inl ?_,?_⟩⟩
  · exact Classical.byContradiction fun d => a ⟨u,v,d,p⟩
  rintro (rfl|⟨b,c⟩)
  · rfl
  exact b.symm.trans c

variable [DecidableEq R]

theorem describe (a : Checked limited ok f tree) :
    ∃ s ws, Ready limited ok f s ws ∧ Same (record f tree) (pinKey f s ws) := by
  obtain ⟨s,b⟩ := center a.2
  have e : Same (record f tree) (pinKey f s (route f tree s)) := by
    intro x y
    rw [b x y,pin,HistoryAdaptiveSample.path,HistoryAdaptiveSample.path]
  exact ⟨s,_,⟨a.1.1 s,(identified e).mp a.1.2⟩,e⟩

theorem realize (r : HistoryAdaptiveCell.Rich f) (a : Ready limited ok f s ws) :
    ∃ tree, Checked limited ok f tree ∧ Same (record f tree) (pinKey f s ws) := by
  obtain ⟨tail,o,i⟩ := r
  let t := refineTree f ws s tail
  have e : Same (record f t) (pinKey f s ws) := fun _ _ => (cut i).trans pin.symm
  refine ⟨t,⟨⟨HistoryAdaptiveFiber.legal a.1 o,(identified e).mpr a.2⟩,?_⟩,e⟩
  intro x y u v d b l p
  exact (cut i).mpr (.inr ⟨(((cut i).mp l).resolve_left d).1,
    (((cut i).mp p).resolve_left b).1⟩)

#print axioms center
#print axioms describe
#print axioms realize
end HistoryAdaptiveStatic
end Envelope
