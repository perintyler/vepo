import SlotRun
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

def stack (u : Word) : Nat → Word
  | 0 => u
  | r+1 => stack u r ++ u

def trial (ids : Word) (T r : Nat) := stack (middle ids T) r ++ ForkLadder.upper ids T

@[simp] theorem stackLength : (stack u r).length=(r+1)*u.length := by
  induction r with
  | zero => simp [stack]
  | succ r ih => rw [stack,List.length_append,ih,Nat.succ_mul (r+1)]

@[simp] theorem stackMem : x∈stack u r ↔ x∈u := by
  induction r with
  | zero => rfl
  | succ r ih => simp [stack,ih]

theorem clearStack : (stack u r).eraseDups=u.eraseDups := by
  induction r with
  | zero => rfl
  | succ r ih =>
    rw [stack,List.eraseDups_append,ih]
    have e : u.removeAll (stack u r)=[] := by
      apply List.eq_nil_iff_forall_not_mem.mpr
      intro x
      simp [List.removeAll]
    simp [e]

theorem distinctTrial (d : ids.Nodup) :
    (trial ids T r).eraseDups=ForkLadder.raw ids ids T := by
  rw [←noDup (distinct d d (T:=T)),ForkLadder.raw,trial,List.eraseDups_append,List.eraseDups_append,clearStack]
  simp [List.removeAll]

theorem trialLength :
    (trial ids T r).length=(r+2)*ids.length := by
  simp [trial,ForkLadder.upper,middle,Nat.succ_mul]

theorem trialMem : x∈trial ids T r ↔ x∈ForkLadder.raw ids ids T := by
  simp only [trial,ForkLadder.raw,List.mem_append,stackMem]

#print axioms clearStack
#print axioms distinctTrial
#print axioms trialLength
end ForkRepeat
end Envelope
