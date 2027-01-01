import ReturnQuiet
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

def plan (ids : Word) (T i k : Nat) :=
  if ids.length<k then ForkSkew.emit ids (layers ids T k) T i (rounds ids k)
  else ForkRepeat.packet ids T i k

def run (ids : Word) (T i k : Nat) (es : Edges) :=
  ForkLadder.accept (trim es T) (plan ids T i k)

theorem size (d : ids.Nodup) :
    let p := plan ids T i k
    p.inputs.eraseDups.length=2*ids.length ∧ p.inputs.length=minimumLength ids i k := by
  simp only [plan]
  split
  · rename_i t
    exact lengths d t
  rename_i t
  refine ⟨?_,ForkRepeat.trialLength.trans (matchesLength (.inl (Nat.le_of_not_gt t)))⟩
  change (ForkRepeat.trial ids T (ForkRepeat.more ids i k)).eraseDups.length=_
  rw [ForkRepeat.distinctTrial d]
  simp [ForkLadder.raw,ForkLadder.middle,ForkLadder.upper]
  omega

theorem check (s : Domain ids B i k) (l : B≤T)
    (g : Bound (visible ids) (expose ids es) T) (t : detects ids es i k) :
    run ids T i k es=true ↔ InClass ids B i es := by
  have c : Bound (visible ids) (expose ids (trim es T)) T := by rwa [trimLaw g]
  simp only [run,plan]
  split
  · rename_i b
    rw [ForkSkew.observe c isolated s (config s l b).1,trimLaw g,long s l b g t]
  rename_i b
  rw [ForkRepeat.packet,ForkRepeat.observe c isolated s (ForkRepeat.params s l).1,trimLaw g,
    compact s l (Nat.le_of_not_gt b) g t]

theorem cyclic (s : Domain ids B i h) (l : B≤T) (p : allowed ids i h T es) :
    run ids T i (ForkSlots.capacity ids h T+1) es=true ↔ InClass ids B i es :=
  check {s with slots:=by omega} l p.2 (eitherBound s l p).1

theorem quietRun (s : Domain ids B i h) (l : B≤T) (p : restricted ids i h T es) :
    ForkSkew.run ids T i h es=true ↔ InClass ids B i es :=
  check (shrink s l) l p.1.2 ((eitherBound s l p.1).2 p.2)

#print axioms size
#print axioms check
#print axioms cyclic
#print axioms quietRun
#print axioms optimal
end ForkReturn
end Envelope
