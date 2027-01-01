import RepeatTop
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

theorem bestRaw (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) (l : ids.length+r≤w.length)
    (f : Direct (visible ids) H i) (z : Limit (visible ids) H i (ids.length+r+1)) :
    Best (J ids w T H) (trial ids T r) i ((trial ids T r).length*2) := by
  have t := bestTop g e s b a l f z
  constructor
  · have m : Sum (J ids w T H) (stack (middle ids T) r) i ((stack (middle ids T) r).length*2) := by
      apply flat
      intro x p
      obtain ⟨y,v,rfl⟩ := List.mem_map.mp (stackMem.mp p)
      exact ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self (.old (f.1 y v))
    exact Residual.sumAppend.mpr ⟨_,_,m,t.1,by simp only [trial,List.length_append,ForkLadder.upper,List.length_map];omega⟩
  intro c n p
  obtain ⟨j,k,m,h,rfl⟩ := Residual.sumAppend.mp p
  simp only [trial,ForkLadder.upper,List.length_append,List.length_map]
  rcases Nat.lt_or_ge c T with u|u
  · by_cases v : c∈ids
    · have := charge g e s.clean v m
      have d := visibleCost g a s.clean l z v h
      unfold Before at *
      omega
    have t1 : (stack (middle ids T) r).length*2≤j := by
      apply (minimum m ?_).1
      intro y h n t
      obtain ⟨x,g',rfl⟩ := List.mem_map.mp (stackMem.mp h)
      exact (hiddenCost g e v u g' t).1
    have := t.2 c k h
    unfold Before at *
    omega
  have := freshStack g s.many u m
  have := freshUpper g s.many a u h
  unfold Before
  omega

#print axioms bestRaw
end ForkRepeat
end Envelope
