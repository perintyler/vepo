import BranchDiagnosisWalk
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

variable {xs : List (Pattern n)}

def candidates (ts : List (List (Event (Pattern n) E))) :=
  (Numbering.hits ts).map invert ++ (entries ts).flatMap around

theorem linear (ts : List (List (Event (Pattern n) E))) :
    (candidates ts).length=(Numbering.hits ts).length+(entries ts).length*n := by
  have p (l : List (Pattern n)) : (l.flatMap around).length=l.length*n := by
    induction l with
    | nil => simp
    | cons x l ih =>
      rw [List.flatMap_cons,List.length_append,ih,List.length_cons,Nat.succ_mul]
      simp [around,Nat.add_comm]
  simp [candidates,p]

theorem localEdge (u : s∈entries ts) (i : Fin n) : toggled s i∈candidates ts :=
  List.mem_append.mpr (.inr (List.mem_flatMap.mpr
    ⟨s,u,(near _ _).mpr ⟨i,rfl⟩⟩))

theorem backtrack (a : Swap s t) (qs : List (Fin n)) (p : trail s t qs∈entries ts)
    (z : ∀ x∈candidates ts, Swap s x → x∈entries ts) : t∈entries ts := by
  induction qs generalizing t with
  | nil => exact p
  | cons i qs ih =>
    have u := ih (preserve a i) p
    rcases replaces s t i with e|e
    · rwa [e] at u
    exact z _ (by rw [e]; exact localEdge u i) a

theorem sweep (m : s∈Numbering.hits ts) (a : Swap s t) (b : t∉entries ts) :
    ∃ u∈candidates ts, Swap s u ∧ u∉entries ts := by
  apply Classical.byContradiction
  intro h
  have z (x) (p : x∈candidates ts) (f : Swap s x) : x∈entries ts :=
    Classical.byContradiction (fun e => h ⟨_,p,f,e⟩)
  apply b
  apply backtrack a (List.finRange n) _ z
  apply z _ _ (remains a _)
  rw [terminal]
  exact List.mem_append.mpr (.inl (List.mem_map_of_mem m))

#print axioms linear
#print axioms localEdge
#print axioms backtrack
#print axioms sweep
end HistoryBranchDiagnosis
end Envelope
