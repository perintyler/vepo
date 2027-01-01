import ViewReducedSplit
namespace Envelope
namespace HistoryReducedPair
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

open HistoryBranchSupport
theorem uncovered (a : Identified ok (profile gs)) (p : ¬∃ g∈gs, Isolates s g i) :
    Free ok s i := by
  intro x m d
  have v : Recognizes gs x := fun y e => a x m y e.symm
  obtain ⟨g,l,b⟩ := (HistoryBranchPool.criterion.mp v) i
  exact p ⟨g,l,HistoryBranchSupport.weaken d b⟩

theorem exposed (a : Identified ok (profile gs)) (e : profile gs s=profile gs t)
    (d : s≠t) : ∃ i, Free ok s i := by
  apply Classical.byContradiction
  intro h
  apply d
  symm
  apply HistoryBranchPool.sufficient _ _ e.symm
  intro i
  exact Classical.byContradiction fun p => h ⟨i,uncovered a p⟩

theorem possible :
    (∃ i, Free (exempt limited ok) s i) ↔
      ∃ ws, Allow limited ok (Reduced n) ws ∧ ∃ t, Reduced n ws s=Reduced n ws t ∧ s≠t := by
  constructor
  · rintro ⟨i,p⟩
    refine ⟨_,admissible (safe p),toggled s i,?_,Ne.symm (flipNe _ _)⟩
    rw [Reduced,(wordList _).2]
    exact (hard s i).symm
  rintro ⟨ws,l,t,e,d⟩
  apply exposed _ e d
  intro x m
  obtain ⟨v,u⟩ := Bool.and_eq_true_iff.mp m
  exact l.2 v x u

theorem richRed : Rich (Allow limited ok (Reduced n)) (Reduced n) := by
  obtain ⟨w,o,a⟩ := existsHit (n:=n) (fun _ => true)
  exact ⟨w,⟨o,fun _ x _ => a x rfl⟩,fun x y e => (a x rfl y e).symm⟩

def Compare (E : Type) (limited : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool) :=
  EveryPair E xs ok (Allow limited ok (Reduced n)) (Reduced n)

theorem law :
    Compare E limited xs ok ↔ Contains xs ok ∧ ((∃ x, ok x=true) →
      ∀ s, (∃ i, Free (exempt limited ok) s i) → s∈xs) := by
  rw [Compare,HistoryMenuPair.criterion richRed]
  apply and_congr_right
  intro _
  constructor
  · rintro h z s ⟨_,p⟩
    exact compulsory (h z) p
  intro h z w l u _ b
  exact liftImplication (fun s t e d => h z s (possible.mpr ⟨w,l,t,e,d⟩)) b

theorem all :
    Compare E false xs ok ↔ Contains xs ok ∧ ((∃ x, ok x=true) → Full xs) := by
  rw [law]
  refine and_congr_right fun a => ⟨?_,fun h z s _ => h z s⟩
  intro h z s
  obtain ⟨x,m⟩ := z
  by_cases d : s=x
  · exact d.symm ▸ a x m
  have v : ∃ i, s i≠x i := by
    apply Classical.byContradiction
    intro p
    exact d (funext fun j => Classical.byContradiction fun e => p ⟨j,e⟩)
  obtain ⟨i,_⟩ := v
  exact h ⟨x,m⟩ s ⟨i,by simp [Free,exempt]⟩

#print axioms uncovered
#print axioms exposed
#print axioms possible
#print axioms richRed
#print axioms law
#print axioms all
end HistoryReducedPair
end Envelope
