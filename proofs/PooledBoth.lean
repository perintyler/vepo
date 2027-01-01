import PooledWin
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open ForkLoss ForkHorizon ForkLimited

theorem mixed (m : Many (visible ids)) : Mixed ids := by
  obtain ⟨a,b,x,y,d⟩ := m
  exact ⟨a,x,b,y,d⟩

theorem many (m : Many (visible ids)) : 2≤ids.length := by
  cases ids with
  | nil => simp [Many,visible] at m
  | cons x w =>
    obtain ⟨y,v,d⟩ := RankedFork.other m x
    have a := List.length_pos_of_mem ((List.mem_cons.mp v).resolve_left (Ne.symm d))
    simp only [List.length_cons]
    omega

def bothBits (ids : Word) (H : Row) (T i k : Nat) :=
  let w := tags ids T k
  Picks (Path (ForkGate.build T 0 ids) H) (ForkGate.ports T 0 ids) i ∧
  Picks (Path (fan ids w T) H) (inputs T w) i

theorem through (s : Domain ids B i h) (g : Bound (visible ids) H T)
    (b : i<T) (r : UnitRows (visible ids) H) :
    bothBits ids H T i k ↔ Through (visible ids) H (row (visible ids) B i) (max ids.length k) := by
  have t := many s.many
  have o : Over (visible ids) ids := fun _ m => m
  obtain ⟨a,u,z⟩ := tagsLaw (k:=k) s.clean g.visible
  have l : 2≤(tags ids T k).length := by omega
  rw [bothBits,ForkGate.lexical g o t b,ForkGate.gate r o s.invisible,
    ←z,ForkClass.criterion r s.many s.invisible s.pos l]
  constructor
  · rintro ⟨d,q⟩
    have f := (ones r o s.invisible d.1).2 rfl
    exact (pool g s.many a l b r s.invisible f u).mp q
  intro d
  exact ⟨wins r d.1 d.2 o (mixed s.many) (by omega),
    (pool g s.many a l b r s.invisible d.1.1 u).mpr d⟩

theorem dagCase (s : Domain ids B i h) (a : Fits ids es i h)
    (g : Bound (visible ids) (expose ids es) T) (b : i<T) :
    bothBits ids (expose ids es) T i (h+1) ↔ InClass ids B i es := by
  obtain ⟨z,u,l,f⟩ := a
  rw [through s g b unit,member s]
  exact dag s.many (world s) f z ⟨by have := s.slots;omega,.inl (by omega)⟩

theorem cycles (s : Domain ids B i h) (p : hs.length≤h) (a : Covers ids es hs)
    (g : Bound (visible ids) (expose ids es) T) (b : i<T) :
    bothBits ids (expose ids es) T i (h+2) ↔ InClass ids B i es := by
  rw [through s g b unit,member s]
  exact horizon s.many (world s) (hidden a) ⟨by omega,.inl (by omega)⟩

#print axioms through
#print axioms dagCase
#print axioms cycles
end ForkPool
end Envelope
