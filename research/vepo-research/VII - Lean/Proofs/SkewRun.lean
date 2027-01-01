import SkewReport
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

def packet (ids : Word) (T i h : Nat) :=
  let c := ForkSlots.capacity ids h T
  if ids.length<c then emit ids (layers ids T c) T i (rounds ids c)
  else ForkRepeat.boundedPacket ids T i h

def run (ids : Word) (T i h : Nat) (es : Edges) :=
  ForkLadder.accept (ForkSlots.trim es T) (packet ids T i h)

theorem size (d : ids.Nodup) :
    let p := packet ids T i h
    p.inputs.eraseDups.length=2*ids.length ∧
      p.inputs.length=minimumLength ids i (ForkSlots.capacity ids h T) := by
  simp only [packet]
  split
  · rename_i t
    exact lengths d t
  rename_i t
  obtain ⟨v,w⟩ := ForkRepeat.size (T:=T) (h:=h) (i:=i) d
  exact ⟨v,w.trans (matchesLength (.inl (Nat.le_of_not_gt t)))⟩

theorem check (g : Bound (visible ids) (expose ids es) T)
    (s : Domain ids B i h) (l : B≤T) (v : Fits ids es i h) :
    run ids T i h es=true ↔ InClass ids B i es := by
  simp only [run,packet]
  split
  · rename_i t
    have c : Bound (visible ids) (expose ids (ForkSlots.trim es T)) T := by rwa [ForkSlots.trimLaw g]
    have a := (config (ForkSlots.shrink s l) l t).1
    rw [observe c ForkSlots.isolated s a,ForkSlots.trimLaw g,limited g s l v t]
  exact ForkRepeat.decideLaw g s l v

#print axioms check
#print axioms size
#print axioms price
end ForkSkew
end Envelope
