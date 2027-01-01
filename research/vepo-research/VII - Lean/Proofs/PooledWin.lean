import PooledSum
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem win (g : Bound (visible ids) H T) (m : Many (visible ids)) (a : ids⊆w)
    (t : 2≤w.length) (b : i<T) (r : UnitRows (visible ids) H) (v : i∉ids)
    (l : linked ids H i) :
    Picks (Path (fan ids w T) H) (inputs T w) i ↔ Best (avoid ids H) w i w.length := by
  have p := target (w:=w) m l
  have q : 2≤(inputs T w).length := by simpa [inputs]
  rw [Picks,and_iff_right q]
  constructor
  · rintro ⟨n,s,f⟩
    obtain ⟨k,h,rfl⟩ := (shift g b (List.Subset.refl w)).mp s
    have u := f i _ ((shift g b (List.Subset.refl w)).mpr ⟨_,p,rfl⟩)
    have e := (low r v h).1
    unfold Before at u
    have : k=w.length := by omega
    subst k
    refine ⟨h,?_⟩
    intro c j d
    have z : c<T := by
      obtain ⟨x,_,y,_,_⟩ := m
      obtain ⟨_,⟨_,_,_,z⟩,_⟩ := entry d (a y)
      exact (g.row _ _ _ z).2
    have := f c _ ((shift g z (List.Subset.refl w)).mpr ⟨_,d,rfl⟩)
    unfold Before at *
    omega
  intro h
  refine ⟨_,(shift g b (List.Subset.refl w)).mpr ⟨_,p,rfl⟩,?_⟩
  intro c j d
  obtain ⟨k,e,rfl⟩ := (shift g (old g m a d) (List.Subset.refl w)).mp d
  have := h.2 c k e
  unfold Before at *
  omega

theorem pool (g : Bound (visible ids) H T) (m : Many (visible ids)) (a : ids⊆w)
    (t : 2≤w.length) (b : i<T) (r : UnitRows (visible ids) H) (v : i∉ids)
    (l : linked ids H i) (u : w.Nodup) :
    Picks (Path (fan ids w T) H) (inputs T w) i ↔
      Direct (visible ids) H i ∧ Limit (visible ids) H i w.length :=
  (win g m a t b r v l).trans (criterion r m l a u)

#print axioms win
#print axioms pool
end ForkPool
end Envelope
