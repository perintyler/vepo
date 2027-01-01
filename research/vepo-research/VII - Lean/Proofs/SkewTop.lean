import SkewMust
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

theorem freshExtra (g : Bound (visible ids) H T) (m : Many (visible ids))
    (b : T≤c) (p : Sum (J ids w T H) (stack (middle ids T) r) c n)
    (u : Sum (J ids w T H) (extra ids T i) c j) : (extra ids T i).length*2≤j := by
  have localCost : ∀ x∈ids, ∀ k, J ids w T H (ForkLadder.code T (mid x)) c k →
      (c=ForkLadder.code T (mid x) ∨ c=ForkLadder.code T (helper x)) ∨ c=T ∧ k=2 := by
    intro x v k h
    rcases viaMid g v h with t|t|⟨_,e,_⟩|t|⟨_,⟨_,_,_,e⟩,_⟩
    · exact .inl (.inl t.1)
    · exact .inl (.inr t.1)
    · exact (Nat.not_le_of_gt (g.row _ _ _ e).2 b).elim
    · exact .inr t
    exact (Nat.not_le_of_gt (g.row _ _ _ e).2 b).elim
  apply (minimum u ?_).1
  intro x u k h
  obtain ⟨y,v,rfl⟩ := List.mem_map.mp u
  obtain ⟨z,t,d⟩ := RankedFork.other m y
  obtain ⟨_,e,_⟩ := entry p (stackMem.mpr (List.mem_map.mpr ⟨_,t,rfl⟩))
  rcases localCost y (extraMem.mp v).1 k h with (rfl|rfl)|q
  · have := localCost z t _ e
    simp [d] at this
    simp only [ForkLadder.code] at this
    omega
  · have := localCost z t _ e
    simp [d] at this
    simp only [ForkLadder.code] at this
    omega
  exact Nat.le_of_eq q.2.symm


theorem visibleUpper (g : Bound (visible ids) H T) (a : ids⊆w) (d : ids.Nodup)
    (f : Far ids H k) (l : k≤w.length+2)
    (v : y∈ids) (p : Sum (J ids w T H) (ForkLadder.upper ids T) y n) :
    ids.length+k+1≤n := by
  have b := g.visible y v
  have h : ids.length*1+(k+2)≤n+1 := by
    apply specialMin (f:=fun x => ForkLadder.code T (tip x)) d v (fun _ => topCost g v a f l) _ p
    intro x t _ k p
    rcases topLow g (a t) b p with ⟨_,_,q⟩|q <;> omega
  omega

theorem top (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) (l : ids.length+r+1≤w.length+2)
    (f : Direct (visible ids) H i) (z : Far ids H (ids.length+r+1)) :
    Best (J ids w T H) (ForkLadder.upper ids T) i (ids.length*2) := by
  constructor
  · rw [Nat.mul_two]
    exact addTop (ForkPool.target s.many f.1) a
  intro c n p
  rcases Nat.lt_or_ge c T with t|t
  · by_cases v : c∈ids
    · have h := visibleUpper g a s.clean z l v p
      exact .inl (by omega)
    exact hiddenCostTop g e s a f t v p
  have := freshUpper g s.many a t p
  unfold Before
  omega

#print axioms visibleUpper
#print axioms top
end ForkSkew
end Envelope
