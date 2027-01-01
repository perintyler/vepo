import BranchCorpusCheck
namespace Envelope
namespace HistoryBranchCorpus
open HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence
  Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
  Cache.Compile Cache.BudgetCompare
variable {E O U : Type} {ts : List (List (Event (Pattern n) E))}

def left : Pattern 2 := point ⟨0,by decide⟩
def right : Pattern 2 := point ⟨1,by decide⟩
def top : Pattern 2 := sameBit 2 true

def sample : List (List (Event (Pattern 2) Unit)) :=
  [[(.ok left,false),(.ok top,false),(.ok right,false),(.error (),false),
    (.ok left,true),(.ok top,true)]]

theorem demands : Numbering.hits sample=[left,top] := rfl
theorem successes : entries sample=[left,top,right,left,top] := rfl

theorem twoBits {x y : Pattern 2} (p : x 0=y 0) (q : x 1=y 1) : x=y := by
  funext i
  have h : i=0 ∨ i=1 := by omega
  rcases h with rfl|rfl <;> assumption

theorem classify (x : Pattern 2) : x∈entries sample ∨ x=HistoryBranchEdge.zero 2 := by
  rw [successes]
  cases a : x 0 <;> cases b : x 1
  · exact .inr (twoBits a b)
  · have e : x=right := twoBits a b
    simp [e]
  · have e : x=left := twoBits a b
    simp [e]
  have e : x=top := twoBits a b
  simp [e]

theorem strict : JointSupport sample ∧ ¬RawSupport sample := by
  constructor
  · constructor
    · intro s _ t _ p
      rcases classify t with m|rfl
      · exact m
      rcases p with ⟨_,⟨i,_,e⟩⟩|⟨i,_,e⟩ <;> cases e
    intro _ _ i
    refine ⟨top,by rw [demands];simp,?_⟩
    have e : i=0 ∨ i=1 := by omega
    rw [successes]
    rcases e with rfl|rfl
    · rw [show toggled top 0=right from twoBits rfl rfl]
      simp
    rw [show toggled top 1=left from twoBits rfl rfl]
    simp
  intro h
  have e := h left (by rw [demands];simp) (HistoryBranchEdge.zero 2) (.inl ⟨0,twoBits rfl rfl⟩)
  rw [successes] at e
  have a : HistoryBranchEdge.zero 2≠left := fun p => Bool.false_ne_true (congrFun p 0)
  have b : HistoryBranchEdge.zero 2≠right := fun p => Bool.false_ne_true (congrFun p 1)
  have c : HistoryBranchEdge.zero 2≠top := fun p => Bool.false_ne_true (congrFun p 0)
  simp [a,b,c] at e

#print axioms demands
#print axioms successes
#print axioms twoBits
#print axioms classify
#print axioms strict
end HistoryBranchCorpus
end Envelope
