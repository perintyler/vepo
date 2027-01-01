import BranchCorpusStrict
namespace Envelope
namespace HistoryBranchAugment
open HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

def Other (D : List (Pattern n)) (i : Fin n) :=
  ∃ x∈D, ∃ j, j≠i ∧ x j=true

def Must (rawOnly : Bool) (D : List (Pattern n)) (t : Pattern n) :=
  ∃ x∈D, (Required x t ∧ (rawOnly=true ∨ Above x t)) ∨
    ∃ i, t=toggled x i ∧ ¬Other D i

def Supported (rawOnly : Bool) (ts : List (List (Event (Pattern n) E))) :=
  if rawOnly then RawSupport ts else JointSupport ts

theorem restricted (m : s∈D) (z : ¬Other D i) (a : t∈D) :
    t=s ∨ t=toggled s i := by
  by_cases d : s=t
  · exact .inl d.symm
  apply Or.inr
  apply flipOnly _ d
  intro j e
  have h (x : Pattern n) (v : x∈D) : x j=false := by
    exact Bool.eq_false_iff.mpr fun b => z ⟨x,v,j,e,b⟩
  exact (h _ m).trans (h _ a).symm

theorem forced (h : Supported rawOnly ts)
    (a : Must rawOnly (Numbering.hits ts) t) : t∈entries ts := by
  obtain ⟨x,p,r⟩ := a
  unfold Supported at h
  split at h
  · rcases r with ⟨u,_⟩|⟨i,e,_⟩
    · exact h x p t u
    exact h x p t (.inl ⟨i,e⟩)
  next b =>
    rcases r with ⟨u,v⟩|⟨i,rfl,z⟩
    · exact h.1 x p t u (v.resolve_left b)
    obtain ⟨y,q,f⟩ := h.2 x p i
    rcases restricted p z q with rfl|e
    · exact f
    exact e ▸ Numbering.included q

#print axioms restricted
#print axioms forced
end HistoryBranchAugment
end Envelope
