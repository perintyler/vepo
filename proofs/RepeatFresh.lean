import RepeatSum
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

theorem freshUpper (g : Bound (visible ids) H T) (m : Many (visible ids)) (a : ids⊆w)
    (b : T≤c) (p : Sum (J ids w T H) (ForkLadder.upper ids T) c n) :
    ids.length*2≤n := by
  suffices h : (ForkLadder.upper ids T).length*2≤n from by simpa [ForkLadder.upper] using h
  apply (minimum p ?_).1
  intro x u k t
  obtain ⟨y,h,rfl⟩ := List.mem_map.mp u
  obtain ⟨z,v,d⟩ := RankedFork.other m y
  obtain ⟨_,e,_⟩ := entry p (List.mem_map.mpr ⟨_,v,rfl⟩)
  rcases freshTop g (a h) b t with (rfl|rfl)|q
  · exact (privateTip g (a v) d.symm (.inl rfl) e).elim
  · exact (privateTip g (a v) d.symm (.inr rfl) e).elim
  exact q.1

theorem freshStack (g : Bound (visible ids) H T) (m : Many (visible ids))
    (b : T≤c) (p : Sum (J ids w T H) (stack (middle ids T) r) c n) :
    (stack (middle ids T) r).length*2≤n := by
  have localCost : ∀ x∈ids, ∀ k, J ids w T H (ForkLadder.code T (mid x)) c k →
      (c=ForkLadder.code T (mid x) ∨ c=ForkLadder.code T (helper x)) ∨ c=T ∧ k=2 := by
    intro x v k h
    rcases viaMid g v h with t|t|⟨_,e,_⟩|t|⟨_,⟨_,_,_,e⟩,_⟩
    · exact .inl (.inl t.1)
    · exact .inl (.inr t.1)
    · exact (Nat.not_le_of_gt (g.row _ _ _ e).2 b).elim
    · exact .inr t
    exact (Nat.not_le_of_gt (g.row _ _ _ e).2 b).elim
  apply (minimum p ?_).1
  intro x u k h
  obtain ⟨y,v,rfl⟩ := List.mem_map.mp (stackMem.mp u)
  obtain ⟨z,t,d⟩ := RankedFork.other m y
  obtain ⟨_,e,_⟩ := entry p (stackMem.mpr (List.mem_map.mpr ⟨_,t,rfl⟩))
  rcases localCost y v k h with (rfl|rfl)|q
  · have := localCost z t _ e
    simp [d] at this
    simp only [ForkLadder.code] at this
    omega
  · have := localCost z t _ e
    simp [d] at this
    simp only [ForkLadder.code] at this
    omega
  exact Nat.le_of_eq q.2.symm

#print axioms freshUpper
#print axioms freshStack
end ForkRepeat
end Envelope
