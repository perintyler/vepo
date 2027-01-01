import LadderHidden
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem force (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (v : i∉ids) (b : i<T) (p : Picks (J ids w T H) (raw ids w T) i) :
    Best (J ids w T H) (raw ids w T) i ((raw ids w T).length*2) ∧ linked ids H i := by
  obtain ⟨_,n,wins⟩ := p
  obtain ⟨a,d⟩ := minimum wins.1 (fun _ u _ t => hiddenRaw g e v b u t)
  have := wins.2 _ _ anchorSum
  unfold Before at this
  have f : n=(raw ids w T).length*2 := by omega
  refine ⟨f ▸ wins,?_⟩
  intro x u
  exact (hiddenCost g e v b u (d f _ (List.mem_append_left _ (List.mem_map.mpr
    ⟨_,u,rfl⟩)))).2 rfl

theorem addTop (p : Sum (avoid ids H) u c n) (a : u⊆w) :
    Sum (J ids w T H) (upper u T) c (n+u.length) := by
  induction u generalizing n with
  | nil => simpa [upper,Sum] using p
  | cons x u ih =>
    obtain ⟨m,k,⟨y,v,d,h⟩,g,rfl⟩ := p
    have r := a List.mem_cons_self
    exact ⟨m+1,k+u.length,step (by simp [labels,r]) (by simp [parents,v,d]) (.old h),
      ih g (fun _ l => a (List.mem_cons_of_mem _ l)),by rw [List.length_cons];omega⟩

theorem direct (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (v : i∉ids) (b : i<T) (p : linked ids H i)
    (q : Picks (J ids w T H) (upper w T) i) :
    Direct (visible ids) H i := by
  obtain ⟨_,n,r⟩ := q
  have lo := (minimum (k:=2) r.1 (by
    intro z m k h
    obtain ⟨x,f,rfl⟩ := List.mem_map.mp m
    exact hiddenTop g e v b f h)).1
  refine ⟨p,?_⟩
  intro x y u f d c _ t z
  have h := r.2 c _ (addTop (ForkPool.pair (w:=w) u f d t z) (List.Subset.refl _))
  simp only [upper,List.length_map] at lo
  unfold Before at h
  omega

#print axioms force
#print axioms direct
end ForkLadder
end Envelope
