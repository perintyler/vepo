import PoolSparse
namespace Envelope
namespace HistoryBranchSupport
open HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {ts : List (List (Event (Pattern n) E))} {x y : Pattern n}

theorem contains (e : profile (sparse s i) y=profile (sparse s i) x) (p : y≠x) :
    Dominates s x i := by
  intro j d a
  have m : both i j∈sparse s i := List.mem_append_right _
    (List.mem_map.mpr ⟨j,by simp [others,d,a],rfl⟩)
  have h := List.map_inj_left.mp e _ m
  have z (v : Pattern n) : clean v (both i j)=true ↔ v i=false ∧ v j=false := by
    rw [zeros]
    simp only [both,decide_eq_true_iff]
    exact ⟨fun r => ⟨r i (.inl rfl),r j (.inr rfl)⟩,by
      rintro ⟨b,c⟩ k (rfl|rfl) <;> assumption⟩
  have f := (z y).symm.trans ((iff_of_eq (congrArg (·=true) h)).trans (z x))
  rw [flip e p] at f
  cases b : x i <;> cases c : x j <;> simp [toggled,d,b,c] at f ⊢

theorem counter (m : s∈Numbering.hits ts)
    (a : ¬∃ x∈Numbering.hits ts, toggled x i∈entries ts ∧ Dominates s x i) :
    Recode.Faithful (corpus ts) id (profile (sparse s i)) ∧ ¬EnoughFor ts (sparse s i) := by
  refine ⟨⟨fun _ _ _ _ e => congrArg (profile _) e,?_⟩,
    fun b => missed s i (b _ m i)⟩
  intro z p w q e
  apply Classical.byContradiction
  intro d
  have u := Numbering.got.mpr q
  rw [flip e d] at u
  exact a ⟨z,Numbering.hit.mpr p,u,contains e d⟩

theorem law (ts : List (List (Event (Pattern n) E))) :
    Universal ts ↔ Supported ts := by
  refine ⟨fun h z p j => ?_,sufficient⟩
  apply Classical.byContradiction
  intro no
  obtain ⟨a,b⟩ := counter (i:=j) p no
  exact b (h _ a)

#print axioms contains
#print axioms counter
#print axioms law
end HistoryBranchSupport
end Envelope
