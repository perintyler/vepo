import SkewTop
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

theorem best (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) (l : ids.length+r+1≤w.length+2)
    (f : Direct (visible ids) H i) (z : Far ids H (ids.length+r+1)) :
    Best (J ids w T H) (inputs ids T i r) i ((inputs ids T i r).length*2) := by
  have t := top g e s b a l f z
  constructor
  · have m : Sum (J ids w T H) (stack (middle ids T) r) i ((stack (middle ids T) r).length*2) := by
      apply flat
      intro x p
      obtain ⟨y,v,rfl⟩ := List.mem_map.mp (stackMem.mp p)
      exact ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self (.old (f.1 y v))
    have j : Sum (J ids w T H) (extra ids T i) i ((extra ids T i).length*2) := by
      apply flat
      intro x p
      obtain ⟨y,v,rfl⟩ := List.mem_map.mp p
      have u := (extraMem.mp v).1
      exact ForkLadder.step (by simp [ForkLadder.labels,u]) List.mem_cons_self (.old (f.1 y u))
    exact Residual.sumAppend.mpr ⟨_,_,Residual.sumAppend.mpr ⟨_,_,m,t.1,rfl⟩,j,by
      simp only [inputs,trial,List.length_append,ForkLadder.upper,List.length_map];omega⟩
  intro c n p
  obtain ⟨d,k,p',q,rfl⟩ := Residual.sumAppend.mp p
  obtain ⟨u,v,m,h,rfl⟩ := Residual.sumAppend.mp p'
  simp only [inputs,trial,ForkLadder.upper,List.length_append,List.length_map]
  rcases Nat.lt_or_ge c T with x|x
  · by_cases y : c∈ids
    · have := ForkRepeat.charge g e s.clean y m
      have d := visibleUpper g a s.clean z l y h
      have b' := pay g e s.clean y q
      unfold Before
      unfold ForkToll.bonus at b'
      split at b' <;> omega
    have t1 : (stack (middle ids T) r).length*2≤u := by
      apply (minimum m ?_).1
      intro b h n t
      obtain ⟨o,g',rfl⟩ := List.mem_map.mp (stackMem.mp h)
      exact (hiddenCost g e y x g' t).1
    have t2 : (extra ids T i).length*2≤k := by
      apply (minimum q ?_).1
      intro b h n t
      obtain ⟨o,g',rfl⟩ := List.mem_map.mp h
      exact (hiddenCost g e y x (extraMem.mp g').1 t).1
    have := t.2 c v h
    unfold Before at *
    omega
  have := freshStack g s.many x m
  have := freshUpper g s.many a x h
  have := freshExtra g s.many x m q
  unfold Before
  omega

#print axioms best
end ForkSkew
end Envelope
