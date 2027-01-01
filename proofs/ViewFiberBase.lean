import ViewAdaptiveDirection
namespace Envelope
namespace HistoryAdaptiveFiber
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
def Two (f : Pattern n → Word → R) (x y : Pattern n) :=
  x≠y ∧ ∃ ws, LegalList n ws ∧ ∀ z, EqualOn f x z ws ↔ z=x ∨ z=y

def Extends (f : Pattern n → Word → R) (x : Pattern n) (base ws : List Word) :=
  LegalList n ws ∧ base ⊆ ws ∧ ∃ y, x≠y ∧ EqualOn f x y ws

open Classical in
noncomputable def size (f : Pattern n → Word → R) (x : Pattern n) (ws : List Word) :=
  ((cube n).filter (fun t => decide (EqualOn f x t ws))).length

theorem least {α : Type} {p : α → Prop} (k : α → Nat) (b : ∃ x, p x) :
    ∃ x, p x ∧ ∀ y, p y → k x≤k y := by
  obtain ⟨x,u⟩ := b
  have v : ∀ a, ∀ t, p t → k t=a → ∃ x, p x ∧ ∀ y, p y → k x≤k y := by
    intro a
    induction a using Nat.strongRecOn with
    | ind a ih =>
      intro t l d
      by_cases h : ∃ y, p y ∧ k y<a
      · obtain ⟨y,m,e⟩ := h
        exact ih (k y) e y m rfl
      exact ⟨t,l,fun y m => by
        have z : ¬ k y<a := fun q => h ⟨y,m,q⟩
        omega⟩
  exact v _ x u rfl

open Classical in
theorem smaller (e : EqualOn f s t ws) (d : f s w≠f t w) :
    size f s (w::ws)<size f s ws := by
  let l := fun qs => (cube n).filter (fun x => decide (EqualOn f s x qs))
  have m (x : Pattern n) (qs) : x∈l qs ↔ EqualOn f s x qs := by
    simp [l,HistoryBranchMask.listed]
  have a : t∉l (w::ws) := fun p => d ((m _ _).mp p w (by simp))
  have b : t::l (w::ws) ⊆ l ws := by
    intro y p
    rcases List.mem_cons.mp p with rfl|q
    · exact (m _ _).mpr e
    exact (m _ _).mpr fun u l => (m _ _).mp q u (List.mem_cons_of_mem _ l)
  have u : (t::l (w::ws)).Nodup :=
    List.nodup_cons.mpr ⟨a,(HistoryBranchAugment.once n).filter _⟩
  exact u.length_le_of_subset b

#print axioms least
#print axioms smaller
end HistoryAdaptiveFiber
end Envelope
