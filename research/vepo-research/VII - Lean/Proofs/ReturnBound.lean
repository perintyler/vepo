import ReturnShift
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

variable (t : Tight q B i h z j) (p : tests q B i h)
include t p

theorem port (v : y∈ids) (c : ids.length<(ForkSlots.capacity ids h T+1)) :
    total q.word (fee q B i y)+((ForkSlots.capacity ids h T+1)-ids.length)+ForkToll.bonus i y≤q.word.length := by
  obtain ⟨x,u,d,_⟩ := outside t.space y y
  have r := ForkSlots.route t.space.toDomain t.low u v d
  have l := ForkSlots.full t.space.toDomain t.low
  rcases shift r t.space p with e|e
  · obtain ⟨n,b,u⟩ := endpoint r t.space.toDomain e
    obtain ⟨m,v,_,a⟩ := charge t v (by omega) (jump r) b.1
    have := a.resolve_left u
    have f := b.2 _ _ (sumCol (gain r t.space.toDomain _) v)
    unfold Before at f
    unfold ForkToll.bonus
    split <;> omega
  have := needed r t.space e
  have := ForkToll.enoughKept t.space t.low t.sep y
  have := keptSize t
  omega


theorem bound : minimumLength ids i ((ForkSlots.capacity ids h T+1))≤q.word.length := by
  unfold minimumLength
  split
  · rename_i c
    have a := leTotal (w:=ids)
      (f:=fun y => total q.word (fee q B i y)+((ForkSlots.capacity ids h T+1)-ids.length)+ForkToll.bonus i y)
      (g:=fun _ => q.word.length) (fun _ v => port t p v c)
    rw [addTotal,addTotal,constTotal,constTotal,laterCount,Nat.mul_comm ids.length q.word.length] at a
    have := aggregate t
    rw [Nat.mul_succ]
    omega
  obtain ⟨a,b⟩ := positions t.space t.low t.sep
  exact Nat.le_trans a b

#print axioms port
#print axioms bound
end ForkReturn
end Envelope
