import WeightFee
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

def total (w : Word) (f : Nat → Nat) := (w.map f).sum

@[simp] theorem nilTotal (f : Nat → Nat) : total [] f=0 := rfl

@[simp] theorem stepTotal (f : Nat → Nat) : total (a::w) f=f a+total w f :=
  List.sum_cons

variable (t : Tight q B i h z j)
include t

theorem charge (v : y∈ids) (c : ids.length≤k+1)
    (d : ForkSlots.changesOnlyAt (ForkExit.base q B i) G i y k) (r : Sum G w y n) :
    ∃ m, Sum (ForkExit.base q B i) w i m ∧ m+total w (fee q B i y)≤n+w.length ∧
      (Sum (ForkExit.base q B i) w y n ∨ m+total w (fee q B i y)+(k+1-ids.length)≤n+w.length) := by
  induction w generalizing n with
  | nil => exact ⟨n,r,by simp,.inl r⟩
  | cons a w ih =>
    obtain ⟨f,l,b,u,rfl⟩ := r
    obtain ⟨m,v,d,h⟩ := unitFee t v c d b
    obtain ⟨j,p,e,z⟩ := ih u
    simp only [stepTotal,List.length_cons]
    refine ⟨m+j,⟨m,j,v,p,rfl⟩,by omega,?_⟩
    rcases h with h|h
    · rcases z with z|z
      · exact .inl ⟨f,l,h,z,rfl⟩
      exact .inr (by omega)
    exact .inr (by omega)

theorem port (v : y∈ids) (c : ids.length<ForkSlots.capacity ids h T) :
    total q.word (fee q B i y)+(ForkSlots.capacity ids h T-ids.length)+ForkToll.bonus i y≤q.word.length := by
  obtain ⟨x,u,d,_⟩ := outside t.space y y
  have r := ForkSlots.route t.space.toDomain t.low u v d
  have l := ForkSlots.full t.space.toDomain t.low
  rcases ForkSlots.shift r t.space t.sep with e|e
  · obtain ⟨n,b,u⟩ := ForkSlots.endpoint r t.space.toDomain e
    obtain ⟨m,v,_,a⟩ := charge t v (by omega) (ForkSlots.jump r) b.1
    have := a.resolve_left u
    have f := b.2 _ _ (sumCol (ForkSlots.greater r t.space.toDomain _) v)
    unfold Before at f
    unfold ForkToll.bonus
    split <;> omega
  have := ForkSlots.needed r t.space e
  have := ForkToll.enoughKept t.space t.low t.sep y
  have := keptSize t
  omega

#print axioms charge
#print axioms port
end ForkWeight
end Envelope
