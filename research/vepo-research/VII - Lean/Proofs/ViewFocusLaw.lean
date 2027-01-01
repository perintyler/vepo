import ViewFocusCover
namespace Envelope
namespace HistoryAdaptiveFocus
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

variable [DecidableEq R] [DecidableEq J]
omit [DecidableEq J] in
theorem sample {u : Pattern n → K} {v : Pattern n → J}
    (a : Pins key u s) (b : Pins second v s) (m : s∈xs)
    (h : OnSample xs key second) : OnSample xs u v := by
  intro x p y q e
  rcases (a x y).mp e with rfl|⟨l,r⟩
  · rfl
  exact (b x y).mpr (.inr ⟨h s m x p l,h s m y q r⟩)

theorem forward (r : HistoryAdaptiveCell.Rich f) (q : HistoryAdaptiveCell.Rich g')
    (h : Compare E limited xs ok f g')
    (a : HistoryAdaptiveSample.Allowed limited ok f tree)
    (b : HistoryAdaptiveSample.Allowed limited ok g' dest)
    (z : ∃ x, ok x=true) (l : OnSample xs (record f tree) (record g' dest)) :
    Coarsens (record f tree) (record g' dest) := by
  intro x y e
  by_cases d : x=y
  · exact congrArg _ d
  obtain ⟨s,m,p⟩ := representative r ((coverage r q h).2.1 z) a d e
  obtain ⟨t,l₁,i⟩ := focus r a s
  obtain ⟨u,l₂,j⟩ := focus q b s
  have k := (ViewSample.law.mp (h t l₁ u l₂)).2 z (sampleCheck.mpr (sample i j m l))
  exact finer j _ _ (k.1 x y ((i x y).mpr (.inr ⟨p.symm,p.symm.trans e⟩)))

theorem reverse (r : HistoryAdaptiveCell.Rich f) (q : HistoryAdaptiveCell.Rich g')
    (h : Compare E limited xs ok f g')
    (a : HistoryAdaptiveSample.Allowed limited ok f tree)
    (b : HistoryAdaptiveSample.Allowed limited ok g' dest)
    (z : ∃ x, ok x=true) (l : OnSample xs (record f tree) (record g' dest))
    (v : OnSample xs (record g' dest) (record f tree)) :
    Coarsens (record g' dest) (record f tree) ∨ Constant ok (record g' dest) := by
  by_cases c : Constant ok (record g' dest)
  · exact .inr c
  have mult : Multiple ok := by
    apply Classical.byContradiction
    intro w
    exact c fun x y u m => congrArg _ (Classical.byContradiction fun d => w ⟨x,y,u,m,d⟩)
  left
  intro x y e
  by_cases d : x=y
  · exact congrArg _ d
  obtain ⟨s,m,p⟩ := representative q ((coverage r q h).2.2 mult) b d e
  obtain ⟨t,l₁,i⟩ := focus r a s
  obtain ⟨u,l₂,j⟩ := focus q b s
  have k := (ViewSample.law.mp (h t l₁ u l₂)).2 z (sampleCheck.mpr (sample i j m l))
  have w := (k.2 (sampleCheck.mpr (sample j i m v))).resolve_right
    (fun h => c (fun x y s t => finer j _ _ (h x y s t)))
  exact finer i _ _ (w x y ((j x y).mpr (.inr ⟨p.symm,p.symm.trans e⟩)))

theorem law (r : HistoryAdaptiveCell.Rich f) (q : HistoryAdaptiveCell.Rich g') :
    Compare E limited xs ok f g' ↔ Cross U limited xs ok f g' := by
  constructor
  · intro h t a u b
    have c := (coverage r q h).1
    apply ViewSample.law.mpr
    exact ⟨fun x m => ⟨x,c x m,m,rfl⟩,fun z l =>
      ⟨forward r q h a b z (sampleCheck.mp l),
        fun v => reverse r q h a b z (sampleCheck.mp l) (sampleCheck.mp v)⟩⟩
  exact fun h t a u b => ViewSample.law.mpr (ViewSample.law.mp (h t a.1 u b.1))

#print axioms sample
#print axioms forward
#print axioms reverse
#print axioms law
end HistoryAdaptiveFocus
end Envelope
