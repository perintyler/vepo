import DualOld
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem force (g : Bound (visible ids) H T) (m : Many (visible ids))
    (b : i<T) (v : i∉ids) (r : UnitRows (visible ids) H)
    (p : Picks (Path (build ids w T) H) (raw ids w T) i) : linked ids H i := by
  obtain ⟨_,n,f,q⟩ := p
  have z := q T _ ((rawCost g m).mpr rfl)
  obtain ⟨j,k,a,d,e⟩ := Residual.sumAppend.mp f
  obtain ⟨x,h,l⟩ := (midOld g b).mp a
  obtain ⟨y,t,s⟩ := (upperOld g b).mp d
  have := (ForkPool.low r v t).1
  obtain ⟨u,o⟩ := ones r (fun _ f => f) v h
  unfold Before at z
  exact o (by omega)

theorem viaCut (g : Bound (visible ids) H T) (m : Many (visible ids))
    (b : i<T) (v : i∉ids) (r : UnitRows (visible ids) H)
    (a : ids⊆w) (p : Picks (Path (build ids w T) H) (upper w T) i) :
    Best (avoid ids H) w i w.length := by
  obtain ⟨_,n,f,q⟩ := p
  have z := q T _ ((upperCost g m).mpr rfl)
  obtain ⟨j,e,rfl⟩ := (upperOld g b).mp f
  have := (ForkPool.low r v e).1
  unfold Before at z
  have : j=w.length := by omega
  subst j
  refine ⟨e,?_⟩
  intro c n t
  obtain ⟨x,_,u,_,_⟩ := m
  obtain ⟨_,⟨_,_,_,h⟩,_⟩ := entry t (a u)
  have := q c _ ((upperOld g (g.row _ _ _ h).2).mpr ⟨_,t,rfl⟩)
  unfold Before at *
  omega

#print axioms force
#print axioms viaCut
end ForkDual
end Envelope
