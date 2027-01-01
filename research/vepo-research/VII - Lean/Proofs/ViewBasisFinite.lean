import ViewBasisQuestion
namespace Envelope
namespace HistoryClassBasis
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
def selections {α : Type} : List α → List (List α)
  | [] => [[]]
  | h::t => let u := selections t; u ++ u.map (h::·)

theorem chooseFilter {α : Type} (l : List α) (p : α → Bool) :
    l.filter p∈selections l := by
  induction l with
  | nil => simp [selections]
  | cons h t ih =>
    cases e : p h
    · simp [selections,e,ih]
    exact List.mem_append_right _ (List.mem_map.mpr ⟨_,ih,by simp [e]⟩)

theorem count {α : Type} (l : List α) : (selections l).length=2^l.length := by
  induction l with
  | nil => rfl
  | cons h t ih => simp [selections,ih,Nat.pow_succ,Nat.mul_two]

def Yields (f : Pattern n → Word → R) (l : List (Pattern n)) (w : Word) :=
  ∃ s, ∀ x, x∈l ↔ f s w=f x w

theorem gather (f : Pattern n → Word → R) (ls : List (List (Pattern n))) :
    ∃ pool, LegalList n pool ∧ pool.length≤ls.length ∧ ∀ l∈ls,
      (∃ w, Over (HistoryBranchClass.allowed n) w ∧ Yields f l w) →
      ∃ w∈pool, Yields f l w := by
  induction ls with
  | nil => exact ⟨[],by simp [LegalList],by simp⟩
  | cons l ls ih =>
    obtain ⟨pool,o,d,h⟩ := ih
    by_cases a : ∃ w, Over (HistoryBranchClass.allowed n) w ∧ Yields f l w
    · obtain ⟨w,p,q⟩ := a
      refine ⟨w::pool,?_,by simpa using d,?_⟩
      · intro v m
        rcases List.mem_cons.mp m with rfl|m
        · exact p
        exact o v m
      intro k m z
      rcases List.mem_cons.mp m with rfl|m
      · exact ⟨w,by simp,q⟩
      obtain ⟨v,b,e⟩ := h k m z
      exact ⟨v,List.mem_cons_of_mem _ b,e⟩
    refine ⟨pool,o,Nat.le.step d,?_⟩
    intro k m z
    rcases List.mem_cons.mp m with rfl|m
    · exact (a z).elim
    exact h k m z

theorem finite (f : Pattern n → Word → R) :
    ∃ pool, Complete f pool ∧ pool.length≤2^(cube n).length := by
  classical
  obtain ⟨pool,o,d,h⟩ := gather f (selections (cube n))
  refine ⟨pool,⟨o,?_⟩,by rwa [count] at d⟩
  intro w p s z a
  let l := (cube n).filter fun x => decide (f s w=f x w)
  have eq (x) : x∈l ↔ f s w=f x w := by simp [l,HistoryBranchMask.listed]
  obtain ⟨v,m,t,e⟩ := h l (chooseFilter ..) ⟨w,p,s,eq⟩
  have b := (e s).mp ((eq s).mpr rfl)
  refine ⟨v,m,fun c => a ((eq z).mp ((e z).mpr (b.trans c))),?_⟩
  exact fun x q => b.symm.trans ((e x).mp ((eq x).mpr (q w (by simp))))

#print axioms chooseFilter
#print axioms count
#print axioms gather
#print axioms finite
end HistoryClassBasis
end Envelope
