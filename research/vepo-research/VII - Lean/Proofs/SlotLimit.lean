import SlotBound
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

def fill (ids : Word) (i h T : Nat) :=
  (free ids i T).take (h-1)

theorem full (s : Domain ids B i h) (l : B≤T) :
    (fill ids i h T).length=capacity ids h T-1 := by
  have := size s l
  rw [fill,List.length_take,capacity]
  omega

theorem route (s : Domain ids B i h) (l : B≤T) (u : x∈ids) (v : y∈ids) (d : x≠y) :
    Route ids (fill ids i h T) B i h T x y := by
  refine ⟨⟨s.low,s.pos,s.invisible,u,v,d⟩,l,distinct.sublist (List.take_sublist ..),
    List.take_subset ..,?_⟩
  have := s.slots
  rw [fill,List.length_take]
  omega

theorem limit (s : Space ids B i h z j) (l : B≤T) (v : y∈ids)
    (p : ForkExit.separates q B i h) :
    ids.length+max ids.length (capacity ids h T-1+ForkToll.bonus i y)≤q.word.length := by
  obtain ⟨x,u,d,_⟩ := ForkExit.outside s y y
  rw [←full s.toDomain l]
  exact lengthBound (route s.toDomain l u v d) s p

def price (ids : Word) (i h T : Nat) :=
  ids.length+ForkLadder.width ids i (capacity ids h T)

theorem required (s : Space ids B i h z j) (l : B≤T)
    (p : ForkExit.separates q B i h) : price ids i h T≤q.word.length := by
  unfold price ForkLadder.width ForkLadder.depth
  split
  · have := limit s l s.three.1 p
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
  have a := limit s l u p
  have := (shrink s.toDomain l).slots
  rw [ForkToll.bonus,ite_eq_left d] at a
  omega

#print axioms full
#print axioms limit
#print axioms required
end ForkSlots
end Envelope
