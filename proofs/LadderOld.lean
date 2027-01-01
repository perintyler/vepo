import LadderCross
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem midBound (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (d : ids.Nodup) (v : y∈ids) (p : Sum (J ids w T H) (middle ids T) y n) :
    ids.length*2≤n+1 := by
  have b := g.visible y v
  have h : ids.length*2+1≤n+2 := by
    apply specialMin (f:=fun x => code T (mid x)) d v _ _ p
    · intro k r
      rcases viaLow g v b r with ⟨_,_,q⟩|⟨_,_,q⟩ <;> omega
    intro x u t k r
    rcases viaLow g u b r with ⟨m,a,q⟩|⟨_,_,q⟩
    · have z : m≠0 := fun l => t (e.zero _ _ (l ▸ a))
      omega
    omega
  omega

theorem upperBound (g : Bound (visible ids) H T) (a : ids⊆w) (u : w.Nodup)
    (f : Limit (visible ids) H i (w.length+1)) (v : y∈ids)
    (p : Sum (J ids w T H) (upper w T) y n) : Before (w.length*2+1) i n y := by
  have b := g.visible y v
  have h : w.length*1+(w.length+2+(if y<i then 1 else 0))≤n+1 := by
    apply specialMin (f:=fun x => code T (tip x)) u (a v) _ _ p
    · intro k r
      rcases topLow g (a v) b r with ⟨m,⟨x,t,d,z⟩,q⟩|q
      · have j := f _ _ t v d _ z
        unfold Before at j
        split <;> omega
      split <;> omega
    intro x t _ k r
    rcases topLow g t b r with ⟨_,_,q⟩|q <;> omega
  unfold Before
  split at h <;> omega

theorem upperHidden (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (a : ids⊆w) (f : Direct (visible ids) H i)
    (b : c<T) (v : c∉ids) (p : Sum (J ids w T H) (upper w T) c n) :
    Before (w.length*2) i n c := by
  obtain ⟨l,d⟩ := minimum (k:=2) p (by
    intro x t k r
    obtain ⟨y,u,rfl⟩ := List.mem_map.mp t
    exact hiddenTop g e v b u r)
  simp only [upper,List.length_map] at l d
  rcases Nat.eq_or_lt_of_le l with rfl|h
  · right
    have q : ∀ x∈w, avoid ids H x c 1 := by
      intro x u
      have r := d rfl _ (List.mem_map.mpr ⟨_,u,rfl⟩)
      rcases topLow g u b r with ⟨m,z,h⟩|h
      · exact (show m=1 by omega) ▸ z
      omega
    obtain ⟨x,t,y,u,r,z,j⟩ := ForkPool.two e v a s.many (by simpa using flat q)
    exact ⟨rfl,f.2 _ _ t u r _ v z j⟩
  exact .inl h

#print axioms midBound
#print axioms upperBound
#print axioms upperHidden
end ForkLadder
end Envelope
