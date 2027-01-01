import WeightGap
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

open Classical in
noncomputable def fee (q : Question ids T) (B i y a : Nat) :=
  if ForkExit.hit (ForkExit.base q B i) i a y then 0 else if a∈ForkExit.kept q B i then ids.length else 1

variable (t : Tight q B i h z j)
include t

theorem localFee (v : y∈ids) (e : ForkExit.base q B i a y n) :
    ∃ m, ForkExit.base q B i a i m ∧ m+fee q B i y a≤n+1 := by
  have h := toTarget t.space t.low v e
  unfold fee
  split
  · exact ⟨_,h,by omega⟩
  rename_i f
  split
  · rename_i r
    exact gap t v r f e
  apply Classical.byContradiction
  intro b
  exact f ⟨n,e,h,fun m p => Nat.lt_of_not_ge fun r => b ⟨m,p,by omega⟩⟩

theorem unitFee (v : y∈ids) (c : ids.length≤k+1)
    (d : ForkSlots.changesOnlyAt (ForkExit.base q B i) G i y k) (e : G a y n) :
    ∃ m, ForkExit.base q B i a i m ∧ m+fee q B i y a≤n+1 ∧
      (ForkExit.base q B i a y n ∨ m+fee q B i y a+(k+1-ids.length)≤n+1) := by
  rcases d _ _ e with u|⟨m,p,h⟩
  · obtain ⟨m,p,h⟩ := localFee t v u
    exact ⟨m,p,h,.inl u⟩
  have a' := ForkPool.many t.space.many
  have z : fee q B i y a≤ids.length := by
    unfold fee
    split
    · omega
    split <;> omega
  exact ⟨m,p,by omega,.inr (by omega)⟩

#print axioms localFee
#print axioms unitFee
end ForkWeight
end Envelope
