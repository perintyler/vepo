import OneRoot
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem bound (g : Bound (visible ids) H T) (m : Many (visible ids))
    (s : cost ids w H c n) : c<T := by
  obtain ⟨x,_,p,_,_⟩ := m
  obtain ⟨_,_,u,_,_⟩ := s
  obtain ⟨_,(a|⟨_,_,_,a,_⟩),_⟩ := entry u (show x∈ids from p)
  all_goals exact (g.row _ _ _ a).2

theorem win (s : Domain ids B i h) (g : Bound (visible ids) H T) (b : i<T)
    (r : UnitRows (visible ids) H) (u : ids⊆w) :
    Picks (Path (build ids w T) H) (tips ids w T) i ↔ accepts ids w H i := by
  have t : 2≤(tips ids w T).length := by have := ForkPool.many s.many;simp [tips];omega
  rw [Picks,and_iff_right t]
  constructor
  · rintro ⟨n,p,q⟩
    obtain ⟨m,a,rfl⟩ := (old g b).mp p
    have z := q T _ ((rootCost g).mpr rfl)
    have l := (lowerCost r s.invisible a).1
    unfold Before at z
    have : m=ids.length+w.length := by omega
    subst m
    refine ⟨a,?_⟩
    intro c j f
    have := q c _ ((old g (bound g s.many f)).mpr ⟨_,f,rfl⟩)
    unfold Before at *
    omega
  rintro ⟨p,q⟩
  refine ⟨_,(old g b).mpr ⟨_,p,rfl⟩,?_⟩
  intro c n f
  rcases Nat.lt_or_ge c T with e|e
  · obtain ⟨m,a,rfl⟩ := (old g e).mp f
    have := q c m a
    unfold Before at *
    omega
  have := only g s.many u e f
  subst c
  have := (rootCost g).mp f
  unfold Before
  omega

theorem single (s : Domain ids B i h) (z : ¬Hard ids B i h)
    (a : Fits ids es i h) (g : Bound (visible ids) (expose ids es) T) (b : i<T) :
    let w := tags ids T h
    Picks (Path (build ids w T) (expose ids es)) (tips ids w T) i ↔ InClass ids B i es := by
  obtain ⟨f,hs,l,p⟩ := a
  obtain ⟨u,v,e⟩ := tagsLaw (k:=h) s.clean g.visible
  have := s.slots
  exact (win s g b unit u).trans ((horizonOne s z l p u v).trans
    ((dag s.many (world s) p f ⟨by omega,.inl (by omega)⟩).trans (member s).symm))

#print axioms win
#print axioms single
end ForkOne
end Envelope
