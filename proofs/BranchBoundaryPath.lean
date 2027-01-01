import BranchBoundaryStart
namespace Envelope
namespace HistoryBranchBoundary
open HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

theorem inside (p : Closed rawOnly ts) (a : s∈Numbering.hits ts) (q : Swap s t)
    (i : Fin n) : step s t i∈entries ts ↔ t∈entries ts := by
  rcases replaces s t i with r|r
  · rw [r]
  constructor
  · intro u
    exact cross p a (r.symm ▸ neighbor u i) q
  intro u
  have w : step s t i=toggled t i := by
    calc
      _ = toggled (toggled (step s t i) i) i := by
        funext j
        by_cases d : j=i <;> simp [toggled,d]
      _ = toggled t i := congrArg (fun x => toggled x i) r.symm
  have b : step s t i∈border ts := by rw [w]; exact neighbor u i
  exact cross p a b (preserve q i)

theorem along (p : Closed rawOnly ts) (a : s∈Numbering.hits ts) (q : Swap s t)
    (qs : List (Fin n)) : trail s t qs∈entries ts ↔ t∈entries ts := by
  induction qs generalizing t with
  | nil => rfl
  | cons i _ ih => exact (ih (preserve q i)).trans (inside p a q i)

theorem allSwaps (p : Closed rawOnly ts) (a : s∈Numbering.hits ts) (q : Swap s t) :
    t∈entries ts := by
  obtain ⟨u,v,r⟩ := start p a q
  have z := along p a q (List.finRange n)
  have y := along p a r (List.finRange n)
  rw [HistoryBranchDiagnosis.terminal] at z y
  exact z.mp (y.mpr v)

#print axioms inside
#print axioms along
#print axioms allSwaps
end HistoryBranchBoundary
end Envelope
