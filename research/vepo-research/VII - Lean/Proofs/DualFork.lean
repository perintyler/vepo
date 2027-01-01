import DualReport
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open EmitGraph

def packet (ids : Word) (T i k : Nat) := emit ids (tags ids T k) T i

theorem criterion (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (b : i<T) :
    accept es (packet ids T i k)=true ↔
      Through (visible ids) (expose ids es) (row (visible ids) B i) (max ids.length k) := by
  obtain ⟨a,u,e⟩ := tagsLaw (k:=k) s.clean g.visible
  rw [packet,observe g z s a u,twoFields g s b unit a u,e]

theorem check (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (b : i<T) (v : Fits ids es i h) :
    accept es (packet ids T i (h+1))=true ↔ InClass ids B i es := by
  obtain ⟨p,hs,l,c⟩ := v
  have := s.slots
  rw [criterion g z s b,member s]
  exact dag s.many (world s) c p ⟨by omega,.inl (by omega)⟩

theorem checkCycles (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (s : Domain ids B i h) (b : i<T) (l : hs.length≤h) (c : Covers ids es hs) :
    accept es (packet ids T i (h+2))=true ↔ InClass ids B i es := by
  rw [criterion g z s b,member s]
  exact horizon s.many (world s) (hidden c) ⟨by omega,.inl (by omega)⟩

theorem gap (s : Space ids B i h x j) (l : B≤T) :
    (∀ es, admissible ids i h T es → (call ids B i T (h+1) es ↔ InClass ids B i es)) ∧
      (∀ q : Question ids T, ¬complete ids B i h T [q]) := by
  refine ⟨fun _ a => dagCall s.toDomain a.2 l (fitsOfSmall a.1),?_⟩
  intro q e
  have := lower s l e
  simp at this

#print axioms check
#print axioms checkCycles
#print axioms gap
end ForkDual
end Envelope
