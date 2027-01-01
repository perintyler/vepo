import BranchSavingsWide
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

theorem exhaustive (h : 3≤n) (a : (saved ts).length=n) (i : Fin n) :
    Saved ts (point i) := by
  by_cases z : HistoryBranchEdge.zero n∈entries ts
  · apply savings.mp
    apply Classical.byContradiction
    intro p
    have m : point i :: saved ts ⊆ (List.finRange n).map point := by
      intro t u
      rcases List.mem_cons.mp u with rfl|q
      · exact List.mem_map.mpr ⟨i,List.mem_finRange _,rfl⟩
      exact rawBound (savings.mp q) z
    have e := (List.nodup_cons.mpr ⟨p,distinct ts⟩).length_le_of_subset m
    simp [a] at e
    omega
  have m : saved ts ⊆ [HistoryBranchEdge.zero n] := by
    intro t u
    obtain ⟨_,v⟩ := location (savings.mp u)
    exact List.mem_singleton.mpr (v.resolve_left (fun p => z (Numbering.included p.1))).2
  have e := (distinct ts).length_le_of_subset m
  simp [a] at e
  omega

theorem necessary (h : 3≤n) (a : (saved ts).length=n) : Extreme ts := by
  have m := exhaustive h a
  let i : Fin n := ⟨0,by omega⟩
  obtain ⟨z,⟨x,b,j,_,p⟩,_⟩ := endpoints (m i)
  have each (s : Pattern n) (u : s∈Numbering.hits ts) (k : Fin n) (w : s k=true) :
      s=sameBit n true := by
    funext t
    change s t=true
    cases e : s t
    · have d : k≠t := by rintro rfl; simp [e] at w
      have r : Swap s (point t) := ⟨⟨k,w,by simp [point,d]⟩,t,e,by simp [point]⟩
      exact False.elim ((m t).2 (membership.mpr
        ⟨⟨s,u,.inl ⟨.inr r,.inr (.inl r)⟩⟩,(endpoints (m t)).2.2⟩))
    rfl
  refine ⟨z,by rw [← each x b j p]; exact b,?_,fun k => (endpoints (m k)).2.2⟩
  intro s u
  by_cases c : ∃ k, s k=true
  · obtain ⟨k,v⟩ := c
    exact .inr (each s u k v)
  exact .inl (funext fun k => Bool.eq_false_iff.mpr (fun f => c ⟨k,f⟩))

theorem sharp (h : 3≤n) (ts : List (List (Event (Pattern n) E))) :
    (missing true ts).length=(missing false ts).length+n ↔ Extreme ts := by
  rw [difference,Nat.add_left_cancel_iff]
  exact ⟨necessary h,wide h⟩

#print axioms exhaustive
#print axioms necessary
#print axioms sharp
end HistoryBranchSavings
end Envelope
