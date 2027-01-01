import BranchProjection
namespace Envelope
namespace HistoryBranchHierarchy
open HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

open HistoryBranchAdaptive HistoryBranchSupport
variable {gs : List (Pattern n)}

theorem equivalence : Complete ts answers ↔ Peak ts := by
  constructor
  · intro h
    apply (HistoryBranchSupport.exact ts).mp
    intro g
    obtain ⟨o,e⟩ := wordList g
    have a := h _ o
    rw [good o,allGood o,e] at a
    exact a
  intro h ws o
  rw [good o,allGood o]
  exact (HistoryBranchSupport.exact ts).mpr h _

theorem leaner (h : JointSupport ts) : Peak ts := by
  apply (tops ts).mp
  intro x m i
  by_cases a : ∃ j, j≠i ∧ x j=true
  · obtain ⟨j,d,p⟩ := a
    exact ⟨x,m,h.1 x m _ (.inl ⟨i,rfl⟩) (.inr ⟨j,p,by simp [toggled,d,p]⟩),
      fun _ _ u => u⟩
  obtain ⟨y,p,q⟩ := h.2 x m i
  exact ⟨y,p,q,fun j d u => False.elim (a ⟨j,d,u⟩)⟩

theorem nested :
    (Complete ts HistoryBranchRaw.raw → Complete ts answer) ∧
    (Complete ts answer → Complete ts answers) := by
  rw [HistoryBranchCorpus.rawLaw,HistoryBranchCorpus.law,equivalence]
  exact ⟨weaker,leaner⟩

def topAt (D : List (Pattern n)) (x : Pattern n) (i : Fin n) :=
  ∀ y∈D, Dominates x y i → Dominates y x i

def demand (D : List (Pattern n)) (t : Pattern n) :=
  ∃ x∈D, ∃ i, topAt D x i ∧ t=toggled x i

theorem demandLaw : Complete ts answers ↔
    ∀ t, demand (Numbering.hits ts) t → t∈entries ts := by
  rw [equivalence]
  constructor
  · rintro a _ ⟨x,m,i,p,rfl⟩
    exact a _ _ m p
  exact fun a i x m p => a _ ⟨x,m,i,p,rfl⟩

#print axioms equivalence
#print axioms leaner
#print axioms nested
#print axioms demandLaw
end HistoryBranchHierarchy
end Envelope
