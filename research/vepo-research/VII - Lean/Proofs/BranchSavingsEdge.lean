import BranchSavingsCold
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

def Saved (ts : List (List (Event (Pattern n) E))) (t : Pattern n) :=
  t∈missing true ts ∧ t∉missing false ts

theorem location (h : Saved ts t) :
    ∃ i : Fin n, (HistoryBranchEdge.zero n∈Numbering.hits ts ∧ t=point i) ∨
      (point i∈Numbering.hits ts ∧ t=HistoryBranchEdge.zero n) := by
  obtain ⟨⟨x,m,z⟩,u⟩ := membership.mp h.1
  have r : Required x t := by
    rcases z with ⟨p,_⟩|⟨i,e,_⟩
    · exact p
    exact .inl ⟨i,e⟩
  have a : ¬Above x t := fun w =>
    h.2 (membership.mpr ⟨⟨x,m,.inl ⟨r,.inr w⟩⟩,u⟩)
  obtain ⟨i,v⟩ := bottom r a
  refine ⟨i,?_⟩
  rcases v with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact .inl ⟨m,rfl⟩
  exact .inr ⟨m,rfl⟩

theorem move (i : Fin n) : point i=toggled (HistoryBranchEdge.zero n) i := by
  funext j
  by_cases e : j=i <;> simp [point,toggled,e,HistoryBranchEdge.zero,sameBit]

theorem points (i j : Fin n) (e : point i=point j) : i=j := by
  have eq := congrFun e i
  simpa [point] using eq

theorem tip (i : Fin n) : point i≠HistoryBranchEdge.zero n := by
  rw [move]
  exact flipNe _ _

theorem endpoints (h : Saved ts (point i)) :
    HistoryBranchEdge.zero n∈Numbering.hits ts ∧ Other (Numbering.hits ts) i ∧
    point i∉entries ts := by
  have z := (membership.mp h.1).2
  obtain ⟨_,a⟩ := location h
  have m := (a.resolve_right (fun v => tip _ v.2)).1
  refine ⟨m,Classical.byContradiction ?_,z⟩
  exact fun p => h.2 (membership.mpr ⟨⟨_,m,.inr ⟨i,move i,p⟩⟩,z⟩)

theorem rawBound (h : Saved ts t) (m : HistoryBranchEdge.zero n∈entries ts) :
    t∈(List.finRange n).map point := by
  obtain ⟨i,a⟩ := location h
  rcases a with ⟨_,rfl⟩|⟨_,rfl⟩
  · exact List.mem_map.mpr ⟨i,List.mem_finRange _,rfl⟩
  exact False.elim ((membership.mp h.1).2 m)

#print axioms location
#print axioms move
#print axioms points
#print axioms tip
#print axioms endpoints
#print axioms rawBound
end HistoryBranchSavings
end Envelope
