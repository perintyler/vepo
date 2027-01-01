import DualForce
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem rise (g : Bound (visible ids) H T) (s : Domain ids B i h) (b : i<T)
    (a : ids⊆w) (t : Best (avoid ids H) w i w.length) :
    Best (Path (build ids w T) H) (upper w T) i (w.length*3) := by
  refine ⟨(upperOld g b).mpr ⟨_,t.1,by omega⟩,?_⟩
  intro c n p
  rcases Nat.lt_or_ge c T with l|l
  · obtain ⟨m,d,rfl⟩ := (upperOld g l).mp p
    have := t.2 c _ d
    unfold Before at *
    omega
  have := uniqueRoot g s.many a l p
  subst c
  exact .inr ⟨((upperCost g s.many).mp p).symm,by omega⟩

theorem lift (g : Bound (visible ids) H T) (s : Domain ids B i h) (b : i<T)
    (a : ids⊆w) (t : Best (avoid ids H) w i w.length)
    (p : Best H ids i ids.length) :
    Best (Path (build ids w T) H) (raw ids w T) i (ids.length*2+w.length*3) := by
  have h := rise g s b a t
  refine ⟨Residual.sumAppend.mpr ⟨_,_,(midOld g b).mpr ⟨_,p.1,rfl⟩,h.1,by omega⟩,?_⟩
  intro c n r
  obtain ⟨x,y,j,k,l⟩ := Residual.sumAppend.mp r
  rcases Nat.lt_or_ge c T with u|u
  · obtain ⟨m,d,rfl⟩ := (midOld g u).mp j
    have := p.2 c _ d
    have := h.2 c _ k
    unfold Before at *
    omega
  have := uniqueRoot g s.many a u k
  subst c
  exact .inr ⟨((rawCost g s.many).mp r).symm,by omega⟩

def test (ids w : Word) (T i : Nat) (H : Row) :=
  let J := Path (build ids w T) H
  let xs := raw ids w T
  Picks J xs i ∧ Picks J (maxima J xs) i

theorem twoFields (g : Bound (visible ids) H T) (s : Domain ids B i h) (b : i<T)
    (r : UnitRows (visible ids) H) (a : ids⊆w) (u : w.Nodup) :
    test ids w T i H ↔ Through (visible ids) H (row (visible ids) B i) w.length := by
  have l := s.clean.length_le_of_subset a
  have n := ForkPool.many s.many
  simp only [test,cut g s.many s.clean a u]
  rw [ForkClass.criterion r s.many s.invisible s.pos (by omega)]
  constructor
  · rintro ⟨p,q⟩
    have f := force g s.many b s.invisible r p
    exact (ForkPool.criterion r s.many f a u).mp (viaCut g s.many b s.invisible r a q)
  intro d
  have t := (ForkPool.criterion r s.many d.1.1 a u).mpr d
  have p := wins r d.1 d.2 (fun _ f => f) (mixed s.many) l
  exact ⟨⟨by simp [raw];omega,_,lift g s b a t p⟩,by simp [upper];omega,_,rise g s b a t⟩

#print axioms twoFields
end ForkDual
end Envelope
