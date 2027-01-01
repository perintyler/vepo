import DualBoth
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def call (ids : Word) (B i T k : Nat) (es : Edges) :=
  let w := tags ids T k
  let E := build ids w T
  Same (Path E (expose ids es)) (Path E (row (visible ids) B i)) (raw ids w T)

theorem callLaw (s : Domain ids B i h) (g : Bound (visible ids) (expose ids es) T)
    (l : B≤T) (suf : Sufficient ids es B i (max ids.length k)) :
    call ids B i T k es ↔ InClass ids B i es := by
  have b := Nat.lt_of_lt_of_le s.pos l
  have e : Bound (visible ids) (row (visible ids) B i) T :=
    Attached.raiseBound (RankedFork.bounded s.low) l
  obtain ⟨a,u,z⟩ := tagsLaw (k:=k) s.clean g.visible
  constructor
  · intro p
    have y := (twoFields e s b rowUnit a u).mpr (fun _ _ _ _ _ _ => Iff.rfl)
    have f := (twoFields g s b unit a u).mp
      ⟨(p.2.1 _).mpr y.1,(p.2.2 _).mpr y.2⟩
    rw [z] at f
    exact (member s).mpr (suf.mp f)
  intro v
  have p := (member s).mp v
  exact (full g e unit rowUnit).mpr p _ legal (sep g late) (sep e late) _ over

theorem dagCall (s : Domain ids B i h) (g : Bound (visible ids) (expose ids es) T)
    (l : B≤T) (p : Fits ids es i h) : call ids B i T (h+1) es ↔ InClass ids B i es := by
  obtain ⟨a,hs,v,u⟩ := p
  have := s.slots
  exact callLaw s g l (dag s.many (world s) u a ⟨by omega,.inl (by omega)⟩)

theorem cycleCall (s : Domain ids B i h) (g : Bound (visible ids) (expose ids es) T)
    (l : B≤T) (r : hs.length≤h) (p : Covers ids es hs) :
    call ids B i T (h+2) es ↔ InClass ids B i es :=
  callLaw s g l (horizon s.many (world s) (hidden p) ⟨by omega,.inl (by omega)⟩)

#print axioms dagCall
#print axioms cycleCall
end ForkDual
end Envelope
