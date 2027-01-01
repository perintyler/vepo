import WeightFloor
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

def later (ids : Word) (i : Nat) := ids.filter fun y => decide (i<y)

theorem laterCount : total ids (ForkToll.bonus i)=(later ids i).length := by
  induction ids with
  | nil => rfl
  | cons y ids ih =>
    rw [stepTotal,ih]
    simp only [later,List.filter_cons,ForkToll.bonus]
    by_cases d : i<y <;> simp [d,Nat.add_comm]

def minimumLength (ids : Word) (i C : Nat) :=
  if ids.length<C then ids.length*(C-ids.length+1)+(later ids i).length else 2*ids.length

variable (t : Tight q B i h z j)
include t

theorem bound : minimumLength ids i (ForkSlots.capacity ids h T)≤q.word.length := by
  unfold minimumLength
  split
  · rename_i c
    have a := leTotal (w:=ids)
      (f:=fun y => total q.word (fee q B i y)+(ForkSlots.capacity ids h T-ids.length)+ForkToll.bonus i y)
      (g:=fun _ => q.word.length) (fun _ v => port t v c)
    rw [addTotal,addTotal,constTotal,constTotal,laterCount,Nat.mul_comm ids.length q.word.length] at a
    have := aggregate t
    rw [Nat.mul_succ]
    omega
  obtain ⟨a,b⟩ := positions t.space t.low t.sep
  exact Nat.le_trans a b

#print axioms laterCount
#print axioms bound
end ForkWeight
end Envelope
