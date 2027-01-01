import ViewAllJoint
namespace Envelope
namespace HistoryAllMenus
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

theorem small (h : n<2) (p : s≠t) (q : s≠g) : t=g := by
  funext i
  have l (y : Pattern n) (d : s≠y) : s i≠y i := by
    intro e
    apply d
    funext j
    have : j=i := Fin.ext (by omega)
    exact this.symm ▸ e
  have a := l t p
  have b := l g q
  cases x : s i <;> cases y : t i <;> cases z : g i <;> simp_all

theorem emptySole (h : n<2) (d : s≠t) : Sole f s t := by
  refine ⟨[],by simp [LegalList],fun x y => ⟨fun _ => ?_,by simp [EqualOn]⟩⟩
  by_cases p : x=y
  · exact .inl p
  by_cases a : s=x
  · subst x
    exact .inr (.inl ⟨rfl,small h p d⟩)
  have e := small h a d
  subst x
  exact .inr (.inr ⟨rfl,small h p (Ne.symm d)⟩)

theorem jointSmall (h : n<2) :
    Every E rev xs ok (Joint n) ↔ Contains xs ok ∧ (Need rev ok → Full xs) := by
  rw [general (existsMenu (jointChannel n) jointRep ok)]
  apply and_congr_right
  intro a
  constructor
  · intro l b x
    obtain ⟨y,m⟩ := active b
    by_cases d : x=y
    · exact d.symm ▸ a y m
    exact (forced jointRep (l b) (emptySole h d) d).1
  exact fun u b => automatic (jointChannel n) jointRep (fun x y _ => ⟨u b x,u b y⟩)

def Validate (E : Type) (rev jnt : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool) :=
  if jnt then Every E rev xs ok (Joint n) else Every E rev xs ok (Raw n)

def Core (jnt : Bool) (xs : List (Pattern n)) :=
  if jnt && decide (2≤n) then Positive xs else Full xs

theorem law {jnt : Bool} :
    Validate E rev jnt xs ok ↔ Contains xs ok ∧ (Need rev ok → Core jnt xs) := by
  cases jnt
  · exact raw
  by_cases h : 2≤n
  · simpa [Validate,Core,h] using jointWide (E:=E) (ok:=ok) (xs:=xs) (rev:=rev) h
  simpa [Validate,Core,h] using jointSmall (E:=E) (ok:=ok) (xs:=xs) (rev:=rev) (by omega)

#print axioms small
#print axioms emptySole
#print axioms jointSmall
#print axioms law
end HistoryAllMenus
end Envelope
