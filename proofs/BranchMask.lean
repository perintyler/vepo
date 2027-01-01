import BranchOutside
namespace Envelope
namespace HistoryBranchHidden
open HistoryBranchBias HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

theorem detects (u : Solo n U) (a : Advantage n U x) (s : Fin n → Bool)
    (q : Fin n) (e : q.val+2∉U.parents x) :
    Picks (via U s) (maxima (via U s) [q.val+2,x]) 1 ↔ s q=true := by
  rw [reduce u a s q e]
  have z := costs u a s
  constructor
  · rintro ⟨_,k,h⟩
    have b := common u a q e h.1
    have r : via U s (q.val+2) 0 1 :=
      .old ⟨leaf q,.step ⟨leaf q,.inr ⟨by omega,.inl rfl⟩⟩ (.self _)⟩
    have t := h.2 _ _ (pairSum r z.1)
    unfold Before at t
    unfold price at b
    split at b
    · assumption
    omega
  intro d
  have v : via U s (q.val+2) 1 1 :=
    .old ⟨leaf q,.step ⟨leaf q,.inr ⟨by omega,.inr ⟨rfl,q,rfl,d⟩⟩⟩ (.self _)⟩
  refine ⟨by simp,2,pairSum v z.2.1,fun c k h => ?_⟩
  have b := common u a q e h
  simp [price,d] at b
  unfold Before
  omega

theorem mask (u : Solo n U) (a : Advantage n U x) (s t : Fin n → Bool) :
    Agrees U s t ↔ Outside U x s t := by
  refine ⟨fun h q p => ?_,sufficient u a⟩
  have o : Over (fun y => visible n y ∨ U.fresh y) [q.val+2,x] := by
    intro y m
    rcases List.mem_cons.mp m with rfl|z
    · exact .inl (leaf q)
    exact .inr ((List.mem_singleton.mp z).symm ▸ a.1)
  exact Bool.eq_iff_iff.mpr ((detects u a s q p).symm.trans
    ((h _ o 1).trans (detects u a t q p)))

theorem fails (u : Solo n U) (p : 0<n) :
    ∃ s t : Fin n → Bool, s≠t ∧ Agrees U s t := by
  by_cases b : Favors n U
  · obtain ⟨x,a⟩ := b
    obtain ⟨q,e⟩ := a.2.2.2
    refine ⟨fun _ => false,fun j => decide (j=q),fun h => ?_,(mask u a _ _).mpr ?_⟩
    · have := congrFun h q
      simp at this
    intro j g
    have : j≠q := fun d => g (d.symm ▸ e)
    simp [this]
  exact ⟨fun _ => false,fun _ => true,fun h => Bool.false_ne_true (congrFun h ⟨0,p⟩),
    fun _ o => (blind u b _ _ o).2.2⟩

#print axioms detects
#print axioms mask
#print axioms fails
end HistoryBranchHidden
end Envelope
