import BranchSavingsLow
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

theorem third (h : 3≤n) (i j : Fin n) : ∃ k : Fin n, k≠i ∧ k≠j := by
  by_cases z : i.val≠0 ∧ j.val≠0
  · exact ⟨⟨0,by omega⟩,fun e => z.1 (congrArg Fin.val e.symm),fun e => z.2 (congrArg Fin.val e.symm)⟩
  by_cases y : i.val≠1 ∧ j.val≠1
  · exact ⟨⟨1,by omega⟩,fun e => y.1 (congrArg Fin.val e.symm),fun e => y.2 (congrArg Fin.val e.symm)⟩
  refine ⟨⟨2,by omega⟩,?_,?_⟩ <;> intro e <;> have r := congrArg Fin.val e <;> simp at r <;> omega

def Extreme (ts : List (List (Event (Pattern n) E))) :=
  HistoryBranchEdge.zero n∈Numbering.hits ts ∧ sameBit n true∈Numbering.hits ts ∧
  (∀ s∈Numbering.hits ts, s=HistoryBranchEdge.zero n ∨ s=sameBit n true) ∧
    ∀ i, point i∉entries ts

theorem savedAll (h : 3≤n) (p : Extreme ts) (i : Fin n) : Saved ts (point i) := by
  obtain ⟨z,f,m,v⟩ := p
  have a (j : Fin n) : Other (Numbering.hits ts) j := by
    obtain ⟨k,d,_⟩ := third h j j
    exact ⟨_,f,k,d,rfl⟩
  refine ⟨membership.mpr ⟨⟨_,z,.inl ⟨.inl ⟨i,move i⟩,.inl rfl⟩⟩,v i⟩,?_⟩
  intro b
  obtain ⟨⟨x,u,r⟩,_⟩ := membership.mp b
  rcases r with ⟨w,g⟩|⟨j,_,q⟩
  · rcases m x u with rfl|rfl
    · rcases g with e|⟨⟨⟨_,e,_⟩,_⟩|⟨_,e,_⟩⟩ <;> cases e
    rcases w with ⟨j,e⟩|⟨_,⟨_,e,_⟩⟩
    · obtain ⟨k,d,o⟩ := third h i j
      have y := congrFun e k
      simp [point,d,toggled,o,sameBit] at y
    cases e
  exact q (a j)

theorem wide (h : 3≤n) (p : Extreme ts) : (saved ts).length=n := by
  have m : (List.finRange n).map point ⊆ saved ts := by
    intro t a
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp a
    exact savings.mpr (savedAll h p i)
  have b := (mapOnce _ points (List.nodup_finRange n)).length_le_of_subset m
  exact Nat.le_antisymm (bound _) (by simpa using b)

def ends (n : Nat) : List (List (Event (Pattern n) Unit)) :=
  [[(.ok (HistoryBranchEdge.zero n),false),(.ok (sameBit n true),false),
    (.ok (HistoryBranchEdge.zero n),true),(.ok (sameBit n true),true)]]

theorem achieves (h : 3≤n) : (saved (ends n)).length=n := by
  apply wide h
  have e (i : Fin n) : point i≠sameBit n true := by
    obtain ⟨k,d,_⟩ := third h i i
    intro a
    have v := congrFun a k
    simp [sameBit,point,d] at v
  simp [Extreme,ends,Numbering.hits,entries,Except.toOption,tip,e]

#print axioms third
#print axioms savedAll
#print axioms wide
#print axioms achieves
end HistoryBranchSavings
end Envelope
