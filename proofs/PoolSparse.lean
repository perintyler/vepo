import PoolWitness
namespace Envelope
namespace HistoryBranchSupport
open HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {ts : List (List (Event (Pattern n) E))} {x y : Pattern n}

def point (j : Fin n) : Pattern n := fun k => decide (k=j)

def both (i j : Fin n) : Pattern n := fun k => decide (k=i ∨ k=j)

def others (i : Fin n) := (List.finRange n).filter fun j => j != i

def sparse (s : Pattern n) (i : Fin n) :=
  (others i).map point ++ ((others i).filter s).map (both i)

theorem missed (s : Pattern n) (i : Fin n) :
    ¬∃ g∈sparse s i, Isolates s g i := by
  rintro ⟨g,m,b,d⟩
  simp [sparse,others] at m
  rcases m with ⟨j,z,rfl⟩|⟨j,⟨r,z⟩,rfl⟩
  · simp [point] at b
    exact z b.symm
  exact z (d j (by simp [both]) r)

theorem off (e : profile (sparse s i) y=profile (sparse s i) x)
    {j : Fin n} (d : j≠i) : y j=x j := by
  have m : point j∈sparse s i := List.mem_append_left _
    (List.mem_map.mpr ⟨j,by simp [others,d],rfl⟩)
  have h := List.map_inj_left.mp e _ m
  have r (v : Pattern n) : clean v (point j)=true ↔ v j=false := by simp [zeros,point]
  have := (r y).symm.trans ((iff_of_eq (congrArg (·=true) h)).trans (r x))
  grind

theorem flip (e : profile (sparse s i) y=profile (sparse s i) x) (p : y≠x) :
    y=toggled x i := by
  funext j
  by_cases b : j=i
  · subst j
    have d : y i≠x i := by
      intro m
      exact p (funext fun k => by
        by_cases a : k=i
        · exact a.symm ▸ m
        exact off e a)
    cases a : y i <;> cases b : x i <;> simp [a,b,toggled] at d ⊢
  simp [toggled,b,off e b]

#print axioms missed
#print axioms off
#print axioms flip
end HistoryBranchSupport
end Envelope
