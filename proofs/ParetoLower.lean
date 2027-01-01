import ParetoSense
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

variable {q : Question ids T}

theorem perPort (s : Space ids B i h z j) (l : B≤T) (v : y∈ids)
    (p : ForkReturn.tests q B i h) :
    ids.length+max ids.length (ForkSlots.capacity ids h T+ForkToll.bonus i y)≤q.word.length := by
  obtain ⟨x,u,d,_⟩ := ForkExit.outside s y y
  have r := ForkSlots.route s.toDomain l u v d
  have b := ForkReturn.restrict p
  obtain ⟨a,t⟩ := ForkExit.counts s l b
  have := (ForkExit.positions s l b).2
  have := ForkSlots.full s.toDomain l
  have := (ForkSlots.shrink s.toDomain l).slots
  rcases ForkReturn.shift r s p with e|e
  · have := ForkReturn.needed r s e
    have := ForkToll.enoughRaw s l b v
    omega
  have := ForkReturn.needed r s e
  have := ForkToll.enoughKept s l b y
  omega

theorem fullLower (s : Space ids B i h z j) (l : B≤T)
    (p : ForkReturn.tests q B i h) : cheap ids i (ForkSlots.capacity ids h T+1)≤q.word.length := by
  unfold cheap ForkLadder.width ForkLadder.depth
  split
  · have := perPort s l s.three.1 p
    omega
  rename_i f
  have v : ∃ x∈ids, i<x := by
    apply Classical.byContradiction
    intro a
    apply f
    rw [ForkLadder.earlyLaw]
    intro x u
    have d : i≠x := fun e => s.invisible (e.symm ▸ u)
    exact Nat.lt_of_not_ge fun q => a ⟨x,u,by omega⟩
  obtain ⟨x,u,d⟩ := v
  have a := perPort s l u p
  have := (ForkSlots.shrink s.toDomain l).slots
  rw [ForkToll.bonus,ite_eq_left d] at a
  omega

#print axioms perPort
#print axioms fullLower
end ForkPareto
end Envelope
