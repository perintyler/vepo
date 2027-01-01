import BranchCompactLaw
namespace Envelope
namespace HistoryBranchDiagnosis
open HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

def invert (s : Pattern n) : Pattern n := fun j => !(s j)

def step (s t : Pattern n) (i : Fin n) : Pattern n :=
  fun j => if j=i then !(s j) else t j

theorem replaces (s t : Pattern n) (i : Fin n) :
    step s t i=t ∨ t=toggled (step s t i) i := by
  by_cases h : step s t i=t
  · exact .inl h
  exact .inr (flipOnly (fun j d => by simp [step,d]) h)

theorem preserve (a : Swap s t) (i : Fin n) : Swap s (step s t i) := by
  obtain ⟨⟨j,e,u⟩,⟨k,b,p⟩⟩ := a
  exact ⟨⟨j,e,by simp [step,e,u]⟩,k,b,by simp [step,b,p]⟩

def trail (s t : Pattern n) (qs : List (Fin n)) := qs.foldl (step s) t

theorem coord (s t : Pattern n) (i : Fin n) (qs : List (Fin n)) :
    trail s t qs i=if i∈qs then !(s i) else t i := by
  induction qs generalizing t with
  | nil => simp [trail]
  | cons j l ih =>
    change trail s (step s t j) l i=_
    rw [ih]
    by_cases d : i=j <;> simp [step,d]

theorem terminal (s t : Pattern n) :
    trail s t (List.finRange n)=invert s := by
  funext i
  simp [coord,invert]

theorem remains (p : Swap s t) (qs : List (Fin n)) :
    Swap s (trail s t qs) := by
  induction qs generalizing t with
  | nil => exact p
  | cons i _ ih => exact ih (preserve p i)

#print axioms replaces
#print axioms preserve
#print axioms coord
#print axioms terminal
#print axioms remains
end HistoryBranchDiagnosis
end Envelope
