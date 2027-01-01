import ParetoTop
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

theorem rawBest (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : tops ids T r⊆w) (u : ids.length+r≤w.length)
    (f : Direct (visible ids) H i) (z : Limit (visible ids) H i (ids.length+r+1)) :
    Best (J ids w T H) (inputs ids T r) i ((inputs ids T r).length*2) := by
  have t := topBest g e s b a u f z
  constructor
  · have m : Sum (J ids w T H) (middle ids T) i ((middle ids T).length*2) := by
      apply flat
      intro x p
      obtain ⟨y,v,rfl⟩ := List.mem_map.mp p
      exact ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self (.old (f.1 y v))
    exact Residual.sumAppend.mpr ⟨_,_,m,t.1,by simp [inputs,tops,ForkLadder.raw,List.length_replicate,ForkLadder.upper];omega⟩
  intro c n p
  rcases Nat.lt_or_ge c T with r|r
  · obtain ⟨j,k,m,h,rfl⟩ := Residual.sumAppend.mp p
    simp only [inputs,tops,ForkLadder.raw,List.length_replicate,middle,ForkLadder.upper,List.length_append,List.length_map]
    by_cases v : c∈ids
    · have := midBound g e s.clean v m
      have d := visibleBill g a s.clean u z v h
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
  obtain ⟨j,k,m,h,rfl⟩ := Residual.sumAppend.mp p
  have x := fresh g s.many a r h
  have c := freshStack (r:=0) g s.many r m
  simp only [stack,middle,List.length_map] at c
  simp only [inputs,tops,ForkLadder.raw,List.length_replicate,ForkLadder.upper,middle,List.length_map,List.length_append]
  unfold Before
  omega

#print axioms rawBest
end ForkPareto
end Envelope
