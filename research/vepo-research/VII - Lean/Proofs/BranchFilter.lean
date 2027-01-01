import BranchUnlisted
namespace Envelope
namespace HistoryBranchHidden
open HistoryBranchBias HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

def Agrees (U : Extension) (s t : Fin n → Bool) :=
  ∀ w, Over (fun x => visible n x ∨ U.fresh x) w →
    ∀ c, Picks (via U s) (maxima (via U s) w) c ↔ Picks (via U t) (maxima (via U t) w) c

theorem lowers (u : Solo n U) (a : Advantage n U x) (e : Outside U x s t)
    (z : ∀ y∈w, y∉U.parents x) : Improves (via U s) (via U t) w := by
  have aux : ∀ c i, Envelope.Sum (via U s) w c i →
      ∃ k, Envelope.Sum (via U t) w c k ∧ k≤i := by
    intro c i r
    induction w generalizing i with
    | nil => exact ⟨0,rfl,Nat.zero_le _⟩
    | cons y w ih =>
      obtain ⟨b,l,p,m,rfl⟩ := r
      obtain ⟨j,v,f⟩ := reroute u a e (z y (by simp)) p
      obtain ⟨k,h,g⟩ := ih (fun _ d => z _ (.tail _ d)) l m
      exact ⟨j+k,⟨j,k,v,h,rfl⟩,by omega⟩
  intro c i r
  obtain ⟨k,v,f⟩ := aux c i r
  exact ⟨_,_,v,by unfold Before;omega⟩

theorem cleared (u : Solo n U) (a : Advantage n U x) (h : x∈w) (s : Fin n → Bool) :
    ∀ y∈maxima (via U s) w, y∉U.parents x := by
  classical
  intro y m e
  have p := parent u a.1 e
  have d : x≠y := fun g => u.2.1 y p (g ▸ a.1)
  exact of_decide_eq_true (List.mem_filter.mp m).2 x h d
    ⟨1,.step a.1 e (.old ⟨p,.self _⟩)⟩

theorem sufficient (u : Solo n U) (a : Advantage n U x)
    (e : Outside U x s t) : Agrees U s t := by
  intro v o b
  have r := HistoryBranchLimit.reductions
    (show Leaves.ReachEq (visible n) (graph s).row (graph t).row from
      fun i j _ _ => reaches s t i j) (sep u s) (sep u t) o
  unfold via
  rw [← r]
  by_cases h : x∈v
  · have z := cleared u a h s
    have m := lowers u a e z
    have l := lowers u a (show Outside U x t s from fun q d => (e q d).symm) z
    exact and_congr Iff.rfl (exists_congr fun _ =>
      ⟨Envelope.transfer m l,Envelope.transfer l m⟩)
  have p : Over (visible n) (maxima (via U s) v) := by
    intro y b
    have d := List.mem_eraseDups.mp (List.mem_filter.mp b).1
    exact (o y d).resolve_right fun g => h ((sole u g a.1) ▸ d)
  exact (HistoryZero.picks (sep u s) p).trans ((old s t _ _).trans
    (HistoryZero.picks (sep u t) p).symm)

#print axioms lowers
#print axioms cleared
#print axioms sufficient
end HistoryBranchHidden
end Envelope
