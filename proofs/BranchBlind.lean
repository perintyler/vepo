import BranchDominance
namespace Envelope
namespace HistoryBranchBias
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

theorem keeps (t : Fin n → Bool) (d : c≠1) (h : Envelope.Sum (via U s) w c k) :
    Envelope.Sum (via U t) w c k := by
  induction w generalizing k with
  | nil => exact h
  | cons x w ih =>
    obtain ⟨i,j,p,q,rfl⟩ := h
    exact ⟨i,j,samePath t d p,ih q,rfl⟩

theorem dominate (u : Solo n U) (f : ¬Favors n U)
    (d : c≠1) (o : ¬U.fresh c)
    (h : Envelope.Sum (via U s) w c i) (r : Envelope.Sum (via U t) w 1 j) :
    ∃ k, Envelope.Sum (via U s) w 0 k ∧ k≤j := by
  induction w generalizing i j with
  | nil => exact ⟨0,rfl,Nat.zero_le _⟩
  | cons x w ih =>
    obtain ⟨a,b,p,q,rfl⟩ := h
    obtain ⟨l,m,g,z,rfl⟩ := r
    obtain ⟨k,v,y⟩ := hubCheap u f d o p g
    obtain ⟨e,r,t⟩ := ih q z
    exact ⟨k+e,⟨k,e,v,r,rfl⟩,by omega⟩

theorem freshWin (u : Solo n U) (p : U.fresh c)
    (h : Envelope.Sum (via U s) w c i) (r : Envelope.Sum (via U t) w 1 j)
    (l : 0<w.length) : i<j := by
  have z : i=0 := by
    clear r l
    induction w generalizing i with
    | nil => exact h
    | cons x w ih =>
      obtain ⟨a,b,v,q,rfl⟩ := h
      rw [(freshTarget u v p).2,ih q]
  cases w with
  | nil => simp at l
  | cons x w =>
    obtain ⟨_,_,v,_,_⟩ := h
    have e := (freshTarget u v p).1
    subst x
    obtain ⟨_,_,a,_,rfl⟩ := r
    obtain ⟨_,_,_,_,b⟩ := starts u p (u.2.1 1 (by unfold visible;omega)) a
    omega

theorem stable (u : Solo n U) (f : ¬Favors n U) (t : Fin n → Bool) (d : c≠1)
    (l : 0<w.length) (h : Best (via U s) w c k) : Best (via U t) w c k := by
  refine ⟨keeps t d h.1,fun y j p => ?_⟩
  by_cases e : y=1
  · subst y
    by_cases b : U.fresh c
    · exact .inl (freshWin u b h.1 p l)
    obtain ⟨i,a,z⟩ := dominate u f d b h.1 p
    have b := h.2 0 i a
    unfold Before at *
    omega
  exact h.2 _ _ (keeps s e p)

#print axioms keeps
#print axioms dominate
#print axioms freshWin
#print axioms stable
end HistoryBranchBias
end Envelope
