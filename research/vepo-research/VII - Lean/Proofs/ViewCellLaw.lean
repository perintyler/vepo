import ViewCellClass
namespace Envelope
namespace HistoryAdaptiveCell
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
def RequiredInput (rev limited : Bool) (ok : Pattern n → Bool)
    (f : Pattern n → Word → R) (s : Pattern n) :=
  ok s=true ∨ (Need rev ok ∧ exempt limited ok s=false ∧
    ∃ t, exempt limited ok t=false ∧ Two f s t)

def omitOne (s : Pattern n) := (cube n).filter fun x => decide (x≠s)

theorem memOmit : t∈omitOne s ↔ t≠s := by simp [omitOne,HistoryBranchMask.listed]

theorem twoCell (b : Two f s t) (u : ok s=false) (v : ok t=false)
    (h : Covers xs f ok) : s∈xs := by
  obtain ⟨d,ws,o,a⟩ := b
  have k : Cell f ws s ok := by
    refine ⟨o,⟨t,d,(a t).mpr (.inr rfl)⟩,?_⟩
    intro x q
    rcases (a x).mp q with rfl|rfl
    · exact u
    exact v
  obtain ⟨x,m,y,l,p,g,j⟩ := h ws s k
  have := (a x).mp g
  have := (a y).mp j
  grind

theorem fullExcept (d : ¬RequiredInput rev limited ok f s) (z : Need rev ok) :
    Covers (omitOne s) f (exempt limited ok) := by
  intro ws x a
  obtain ⟨o,⟨y,p,q⟩,l⟩ := a
  by_cases b : EqualOn f x s ws
  · have other : ∃ u, u≠s ∧ EqualOn f x u ws := by
      by_cases e : x=s
      · exact ⟨y,fun m => p (e.trans m.symm),q⟩
      exact ⟨x,e,fun _ _ => rfl⟩
    obtain ⟨u,m,r⟩ := other
    apply Classical.byContradiction
    intro h
    apply d
    refine .inr ⟨z,l s b,u,l u r,Ne.symm m,ws,o,?_⟩
    intro t
    constructor
    · intro e
      by_cases w : t=s
      · exact .inl w
      exact .inr (Classical.byContradiction fun k =>
        h ⟨t,memOmit.mpr w,u,memOmit.mpr m,k,fun j a => (b j a).trans (e j a),r⟩)
    rintro (rfl|rfl)
    · exact fun _ _ => rfl
    exact fun j a => (b j a).symm.trans (r j a)
  exact ⟨x,memOmit.mpr (fun e => b (e ▸ (show EqualOn f x x ws from fun _ _ => rfl))),
    y,memOmit.mpr (fun e => b (e ▸ q)),p,fun _ _ => rfl,q⟩

variable [DecidableEq R]

theorem law (r : Rich f) :
    Against E rev limited xs ok f ↔
      Contains xs ok ∧ (Need rev ok → Covers xs f (exempt limited ok)) := by
  rw [← detection r]
  constructor
  · intro h
    obtain ⟨tree,o,a⟩ := r
    have i (p : Pattern n → Bool) : Identified p (record f tree) :=
      fun x _ y e => (a x y e).symm
    have v := h tree ⟨o,i _⟩
    have c : Contains xs ok := by
      cases rev
      · exact ((ViewProtected.forward (i ok)).mp v).1
      exact ((ViewProtected.reverse (i ok)).mp v).1
    exact ⟨c,fun b t u => (covered c).mp (h t u) b⟩
  exact fun h t u => (covered h.1).mpr (fun b => h.2 b t u)

#print axioms memOmit
#print axioms twoCell
#print axioms fullExcept
#print axioms law
end HistoryAdaptiveCell
end Envelope
