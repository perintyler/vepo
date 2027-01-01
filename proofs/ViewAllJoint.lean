import ViewAllRaw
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

def Positive (xs : List (Pattern n)) := ∀ s, (∃ i, s i=true) → s∈xs

theorem other (h : 2≤n) (i : Fin n) : ∃ j : Fin n, j≠i := by
  by_cases e : i.val=0
  · exact ⟨⟨1,by omega⟩,fun p => by have := congrArg Fin.val p; simp [e] at this⟩
  exact ⟨⟨0,by omega⟩,fun p => e (congrArg Fin.val p.symm)⟩

theorem nonzero (h : 2≤n) (a : AllCollisions xs (Joint n)) : Positive xs := by
  rintro s ⟨i,m⟩
  obtain ⟨j,d⟩ := other h i
  have r : Required s (toggled s j) := .inl ⟨j,rfl⟩
  have b : Above s (toggled s j) := .inr ⟨i,m,by simp [toggled,Ne.symm d,m]⟩
  exact (forced jointRep a (above (jointChannel n) r b) (Ne.symm (flipNe s j))).1

theorem shared (h : 2≤n) (p : Positive xs) : AllCollisions xs (Joint n) := by
  intro ws o a x y e
  symm
  apply HistoryBranchLocal.sufficient (jointChannel n).chain (A:=Required x)
    (fun _ => id) ws o _ y ((bitLaw o).mpr e)
  intro t r v
  by_cases b : Above x t
  · have u : (∃ i, x i=true) ∧ (∃ i, t i=true) := by
      rcases b with ⟨⟨i,m,_⟩,j,_,q⟩|⟨i,m,q⟩
      · exact ⟨⟨i,m⟩,j,q⟩
      exact ⟨⟨i,m⟩,i,q⟩
    exact (a _ (p x u.1) _ (p t u.2) ((bitLaw o).mp v)).symm
  obtain ⟨i,l⟩ := bottom r b
  obtain ⟨j,d⟩ := other h i
  have u : EqualOn answer (zero n) (point i) ws := by
    rcases l with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
    · exact v
    exact fun w m => (v w m).symm
  have z : EqualOn answer (point j) (toggled (point j) i) ws :=
    fun w m => parallel (o w m) (u w m) _
  exact (flipNe (point j) i (a _ (p _ ⟨j,by simp [point]⟩)
    _ (p _ ⟨j,by simp [toggled,d,point]⟩) ((bitLaw o).mp z)).symm).elim

theorem jointWide (h : 2≤n) :
    Every E rev xs ok (Joint n) ↔ Contains xs ok ∧ (Need rev ok → Positive xs) := by
  rw [general (existsMenu (jointChannel n) jointRep ok)]
  exact and_congr_right fun _ => ⟨fun a b => nonzero h (a b),fun a b => shared h (a b)⟩

#print axioms other
#print axioms nonzero
#print axioms shared
#print axioms jointWide
end HistoryAllMenus
end Envelope
