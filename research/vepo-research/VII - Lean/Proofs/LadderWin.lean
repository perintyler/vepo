import LadderOld
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem topBest (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) (u : w.Nodup)
    (f : Direct (visible ids) H i) (z : Limit (visible ids) H i (w.length+1)) :
    Best (J ids w T H) (upper w T) i (w.length*2) := by
  constructor
  · rw [Nat.mul_two]
    exact addTop (ForkPool.target s.many f.1) (List.Subset.refl _)
  intro c n p
  rcases Nat.lt_or_ge c T with r|r
  · by_cases v : c∈ids
    · have t := upperBound g a u z v p
      unfold Before at *
      omega
    exact upperHidden g e s a f r v p
  have t := twoTop g s.many a r p
  simp only [upper,List.length_map] at t
  unfold Before
  omega

theorem rawBest (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) (u : w.Nodup)
    (f : Direct (visible ids) H i) (z : Limit (visible ids) H i (w.length+1)) :
    Best (J ids w T H) (raw ids w T) i ((raw ids w T).length*2) := by
  have t := topBest g e s b a u f z
  constructor
  · have m : Sum (J ids w T H) (middle ids T) i ((middle ids T).length*2) := by
      apply flat
      intro x p
      obtain ⟨y,v,rfl⟩ := List.mem_map.mp p
      exact step (by simp [labels,v]) List.mem_cons_self (.old (f.1 y v))
    exact Residual.sumAppend.mpr ⟨_,_,m,t.1,by simp [raw,upper];omega⟩
  intro c n p
  rcases Nat.lt_or_ge c T with r|r
  · obtain ⟨j,k,m,h,rfl⟩ := Residual.sumAppend.mp p
    simp only [raw,middle,upper,List.length_append,List.length_map]
    by_cases v : c∈ids
    · have := midBound g e s.clean v m
      have d := upperBound g a u z v h
      unfold Before at *
      omega
    have l : (middle ids T).length*2≤j := by
      apply (minimum m ?_).1
      intro y h n t
      obtain ⟨x,g',rfl⟩ := List.mem_map.mp h
      exact (hiddenCost g e v r g' t).1
    simp only [middle,List.length_map] at l
    have := t.2 c k h
    unfold Before at *
    omega
  have := twoRaw g s.many a s.clean r p
  unfold Before
  omega

theorem both (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) (u : w.Nodup) :
    test ids w T i H ↔ Through (visible ids) H (row (visible ids) B i) (w.length+1) := by
  refine ⟨necessary g e s b a u,?_⟩
  intro p
  have := s.clean.length_le_of_subset a
  have := ForkPool.many s.many
  obtain ⟨f,z⟩ := (ForkClass.criterion e s.many s.invisible s.pos (by omega)).mp p
  simp only [test,cut g s.clean a u]
  exact ⟨⟨by simp [raw,middle,upper];omega,_,rawBest g e s b a u f z⟩,
    by simp [upper];omega,_,topBest g e s b a u f z⟩

#print axioms topBest
#print axioms rawBest
#print axioms both
end ForkLadder
end Envelope
