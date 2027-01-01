import ParetoCost
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

theorem topBest (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : tops ids T r⊆w) (l : ids.length+r≤w.length)
    (f : Direct (visible ids) H i) (z : Limit (visible ids) H i (ids.length+r+1)) :
    Best (J ids w T H) (ForkLadder.upper (tops ids T r) T) i ((ids.length+r)*2) := by
  constructor
  · have v := addTop (T:=T) (ForkPool.target s.many f.1) a (H:=H)
    simpa [tops,Nat.mul_two] using v
  intro c n p
  rcases Nat.lt_or_ge c T with t|t
  · by_cases v : c∈ids
    · have h := visibleBill g a s.clean l z v p
      unfold Before at *
      omega
    rw [tops,ForkLadder.upper,List.map_append] at p
    obtain ⟨j,k,u,q,rfl⟩ := Residual.sumAppend.mp p
    have d := hiddenCostTop g e s (basePart a) f t v u
    have m : (ForkLadder.upper (List.replicate r T) T).length*2≤k := by
      apply (minimum q ?_).1
      intro x r n h
      obtain ⟨y,p,rfl⟩ := List.mem_map.mp r
      exact hiddenTop g e v t (a (List.mem_append_right _ p)) h
    simp only [ForkLadder.upper,List.length_map,List.length_replicate] at m
    unfold Before at *
    omega
  have := fresh g s.many a t p
  unfold Before
  omega

theorem reduced (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : tops ids T r⊆w) (l : ids.length+r≤w.length)
    (f : Direct (visible ids) H i) (z : Limit (visible ids) H i (ids.length+r+1)) :
    Picks (J ids w T H) (ForkLadder.upper (tops ids T (min r 1)) T) i := by
  have := ForkPool.many s.many
  refine ⟨by simp [ForkLadder.upper,tops];omega,_,topBest g e s b (shrink a) (by omega) f ?_⟩
  intro x y v u d n h
  have := z _ _ v u d n h
  unfold Before at *
  omega

#print axioms topBest
#print axioms reduced
end ForkPareto
end Envelope
