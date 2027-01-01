import RepeatFresh
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

theorem visibleCost (g : Bound (visible ids) H T) (a : ids⊆w) (d : ids.Nodup)
    (l : ids.length+r≤w.length) (f : Limit (visible ids) H i (ids.length+r+1))
    (v : y∈ids) (p : Sum (J ids w T H) (ForkLadder.upper ids T) y n) :
    Before (ids.length*2+r+1) i n y := by
  have b := g.visible y v
  have h : ids.length*1+(ids.length+r+2+(if y<i then 1 else 0))≤n+1 := by
    apply specialMin (f:=fun x => ForkLadder.code T (tip x)) d v _ _ p
    · intro k t
      rcases topLow g (a v) b t with ⟨m,⟨x,u,d,z⟩,q⟩|q
      · have j := f _ _ u v d _ z
        unfold Before at j
        split <;> omega
      split <;> omega
    intro x t _ k p
    rcases topLow g (a t) b p with ⟨_,_,q⟩|q <;> omega
  unfold Before
  split at h <;> omega

theorem hiddenCostTop (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (a : ids⊆w) (f : Direct (visible ids) H i)
    (b : c<T) (v : c∉ids) (p : Sum (J ids w T H) (ForkLadder.upper ids T) c n) :
    Before (ids.length*2) i n c := by
  obtain ⟨l,d⟩ := minimum (k:=2) p (by
    intro x t k r
    obtain ⟨y,u,rfl⟩ := List.mem_map.mp t
    exact hiddenTop g e v b (a u) r)
  simp only [ForkLadder.upper,List.length_map] at l d
  rcases Nat.eq_or_lt_of_le l with rfl|h
  · right
    have q : ∀ x∈ids, avoid ids H x c 1 := by
      intro x u
      have r := d rfl _ (List.mem_map.mpr ⟨_,u,rfl⟩)
      rcases topLow g (a u) b r with ⟨m,z,h⟩|h
      · exact (show m=1 by omega) ▸ z
      omega
    obtain ⟨x,t,y,u,r,z,j⟩ := ForkPool.two e v (List.Subset.refl ids) s.many (by simpa using flat q)
    exact ⟨rfl,f.2 _ _ t u r _ v z j⟩
  exact .inl h



theorem bestTop (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) (l : ids.length+r≤w.length)
    (f : Direct (visible ids) H i) (z : Limit (visible ids) H i (ids.length+r+1)) :
    Best (J ids w T H) (ForkLadder.upper ids T) i (ids.length*2) := by
  constructor
  · rw [Nat.mul_two]
    exact addTop (ForkPool.target s.many f.1) a
  intro c n p
  rcases Nat.lt_or_ge c T with t|t
  · by_cases v : c∈ids
    · have h := visibleCost g a s.clean l z v p
      unfold Before at *
      omega
    exact hiddenCostTop g e s a f t v p
  have := freshUpper g s.many a t p
  unfold Before
  omega

#print axioms visibleCost
#print axioms bestTop
end ForkRepeat
end Envelope
