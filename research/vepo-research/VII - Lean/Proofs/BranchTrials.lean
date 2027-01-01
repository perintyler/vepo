import BranchCoverage
namespace Envelope
namespace HistoryBranchTrials
open HistoryBranchHidden HistoryBranchBias HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}
variable {us : List Extension} {m : Nat}

def arm (q : Fin n) : Extension := ⟨fun x => x=n+2,fun _ => [q.val+2,1]⟩

theorem armOk (q : Fin n) :
    Solo n (arm q) ∧ Advantage n (arm q) (n+2) ∧ Prune.Narrow (arm q) 2 := by
  refine ⟨⟨⟨⟨n+3,?_⟩,⟨id,?_⟩⟩,?_,⟨[n+2],by simp,?_⟩⟩,
    ⟨rfl,by simp [arm],by simp [arm],q,by simp [arm]⟩,fun _ _ => Nat.le_refl _⟩
  · simp [arm]
  · intro x _ y p
    simp [arm] at p
    left
    unfold visible
    omega
  · simp [arm,visible]
    omega
  simp [arm]

theorem pair {i j : Fin n} (d : i≠j) :
    Identifies n [arm i,arm j] := by
  have h : ∀ U∈[arm i,arm j], Solo n U := by
    simp [(armOk i).1,(armOk j).1]
  apply (allBits h).mpr
  intro q
  have a (b : Fin n) (e : q≠b) : q.val+2∉(arm b).parents (n+2) := by
    have := fun p => e (Fin.ext p)
    simp [arm]
    omega
  by_cases e : q=i
  · exact ⟨_,by simp,(n+2),(armOk j).2.1,a j (e.symm ▸ d)⟩
  exact ⟨_,by simp,(n+2),(armOk i).2.1,a i e⟩

theorem others (q : Fin n) (e : Seen us q) : 2≤n := by
  obtain ⟨U,_,x,⟨_,_,_,j,p⟩,z⟩ := e
  have d : q.val≠j.val := by
    intro h
    rw [h] at z
    exact z p
  omega

#print axioms armOk
#print axioms pair
#print axioms others
end HistoryBranchTrials
end Envelope
