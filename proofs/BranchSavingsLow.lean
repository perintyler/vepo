import BranchSavingsBound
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

theorem noSmall (h : Saved ts (point i)) : 3≤n := by
  obtain ⟨_,⟨s,m,j,d,p⟩,z⟩ := endpoints h
  have v : s i=true := by
    cases e : s i
    · have a : Swap s (point i) :=
        ⟨⟨j,p,by simp [point,d]⟩,⟨i,e,by simp [point]⟩⟩
      exact False.elim (h.2 (membership.mpr ⟨⟨s,m,.inl ⟨.inr a,.inr (.inl a)⟩⟩,z⟩))
    rfl
  apply Classical.byContradiction
  intro w
  have b : point i=toggled s j := by
    funext k
    have r : k=i ∨ k=j := by
      by_cases a : k=i
      · exact .inl a
      apply Or.inr
      apply Fin.ext
      have q : k.val≠i.val := fun y => a (Fin.ext y)
      have g : j.val≠i.val := fun y => d (Fin.ext y)
      omega
    rcases r with rfl|rfl
    · simp [point,toggled,Ne.symm d,v]
    simp [point,toggled,d,p]
  exact h.2 (membership.mpr ⟨⟨s,m,.inl ⟨.inl ⟨j,b⟩,.inr (.inr ⟨i,v,by simp [point]⟩)⟩⟩,z⟩)

theorem nontrivial (h : Saved ts t) : 2≤n := by
  obtain ⟨i,a⟩ := location h
  rcases a with ⟨_,rfl⟩|⟨m,rfl⟩
  · exact Nat.le_trans (by decide) (noSmall h)
  have v : HistoryBranchEdge.zero n=toggled (point i) i := by
    funext j
    by_cases e : j=i <;> simp [HistoryBranchEdge.zero,sameBit,toggled,point,e]
  have b : Other (Numbering.hits ts) i := by
    apply Classical.byContradiction
    intro z
    exact h.2 (membership.mpr ⟨⟨_,m,.inr ⟨i,v,z⟩⟩,(membership.mp h.1).2⟩)
  obtain ⟨_,_,j,d,_⟩ := b
  have q : j.val≠i.val := fun y => d (Fin.ext y)
  omega

theorem low (h : n≤2) (ts : List (List (Event (Pattern n) E))) :
    (saved ts).length≤n-1 := by
  by_cases z : saved ts=[]
  · simp [z]
  obtain ⟨_,u⟩ := List.exists_mem_of_ne_nil _ z
  have y := nontrivial (savings.mp u)
  have m : saved ts ⊆ [HistoryBranchEdge.zero n] := by
    intro t r
    obtain ⟨i,a⟩ := location (savings.mp r)
    rcases a with ⟨_,rfl⟩|⟨_,rfl⟩
    · have f := noSmall (savings.mp r)
      omega
    simp
  have w := (distinct ts).length_le_of_subset m
  simp at w
  omega

theorem two : (saved HistoryBranchCorpus.sample).length=1 := by decide +kernel

#print axioms noSmall
#print axioms nontrivial
#print axioms low
#print axioms two
end HistoryBranchSavings
end Envelope
