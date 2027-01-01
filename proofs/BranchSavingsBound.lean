import BranchSavingsEdge
namespace Envelope
namespace HistoryBranchSavings
open HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

def saved (ts : List (List (Event (Pattern n) E))) :=
  (missing true ts).filter fun t => !(present (missing false ts) t)

theorem savings : t∈saved ts ↔ Saved ts t := by
  simp only [saved,List.mem_filter,Bool.not_eq_true',Bool.eq_false_iff,Ne,presentLaw,Saved]

theorem distinct (ts : List (List (Event (Pattern n) E))) : (saved ts).Nodup :=
  (HistoryBranchAugment.unique _ _).filter _

theorem difference (ts : List (List (Event (Pattern n) E))) :
    (missing true ts).length=(missing false ts).length+(saved ts).length := by
  refine (sameSize (HistoryBranchAugment.unique _ _) (b:=missing false ts ++ saved ts)
    ?_ ?_).trans (List.length_append)
  · refine List.nodup_append.mpr ⟨HistoryBranchAugment.unique _ _,distinct _,?_⟩
    rintro x a _ h rfl
    exact (savings.mp h).2 a
  intro x
  rw [List.mem_append,savings,Saved]
  have q : x∈missing false ts → x∈missing true ts := fun p => (HistoryBranchHierarchy.chain ts).2 p
  grind

theorem bound (ts : List (List (Event (Pattern n) E))) : (saved ts).length≤n := by
  by_cases h : HistoryBranchEdge.zero n∈entries ts
  · have m : saved ts ⊆ (List.finRange n).map point := fun _ u => rawBound (savings.mp u) h
    simpa using (distinct ts).length_le_of_subset m
  have m : saved ts ⊆ [HistoryBranchEdge.zero n] := by
    intro t u
    obtain ⟨_,a⟩ := location (savings.mp u)
    exact List.mem_singleton.mpr (a.resolve_left (fun p => h (Numbering.included p.1))).2
  by_cases z : saved ts=[]
  · simp [z]
  obtain ⟨t,r⟩ := List.exists_mem_of_ne_nil _ z
  obtain ⟨i,_⟩ := location (savings.mp r)
  exact Nat.le_trans ((distinct ts).length_le_of_subset m) (show 1≤n from Nat.zero_lt_of_lt i.isLt)

theorem law (ts : List (List (Event (Pattern n) E))) :
    (missing true ts).length≤(missing false ts).length+n := by
  rw [difference]
  exact Nat.add_le_add_left (bound ts) _

#print axioms savings
#print axioms distinct
#print axioms difference
#print axioms bound
#print axioms law
end HistoryBranchSavings
end Envelope
