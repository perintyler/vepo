import RepeatReport
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

def boundedPacket (ids : Word) (T i h : Nat) := packet ids T i (ForkSlots.capacity ids h T)

def run (ids : Word) (T i h : Nat) (es : Edges) :=
  ForkLadder.accept (ForkSlots.trim es T) (boundedPacket ids T i h)

theorem decideLaw (g : Bound (visible ids) (expose ids es) T)
    (s : Domain ids B i h) (l : B≤T) (v : Fits ids es i h) :
    run ids T i h es=true ↔ InClass ids B i es := by
  have u := ForkSlots.shrink s l
  have b : Bound (visible ids) (expose ids (ForkSlots.inside es T)) T :=
    by rwa [ForkSlots.exposeInside g]
  have t := classify b u l (ForkSlots.fits s l v)
  rw [ForkSlots.exposeInside g,member u,ForkSlots.exposeInside g,←member s] at t
  have c : Bound (visible ids) (expose ids (ForkSlots.trim es T)) T := by rwa [ForkSlots.trimLaw g]
  rw [run,boundedPacket,packet,observe c ForkSlots.isolated s (params u l).1,ForkSlots.trimLaw g]
  exact t

theorem size (d : ids.Nodup) :
    let p := boundedPacket ids T i h
    p.inputs.eraseDups.length=2*ids.length ∧
    p.inputs.length=(more ids i (ForkSlots.capacity ids h T)+2)*ids.length := by
  refine ⟨?_,trialLength⟩
  change (trial ids T (more ids i (ForkSlots.capacity ids h T))).eraseDups.length=_
  rw [distinctTrial d]
  simp [ForkLadder.raw,middle,ForkLadder.upper]
  omega

#print axioms decideLaw
#print axioms size
#print axioms price
end ForkRepeat
end Envelope
