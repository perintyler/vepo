import ParetoJoint
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

theorem dagPrice (s : Space ids B i h z j) (l : B≤T) :
    (decidesAt (admissible ids i h T) ids B i T d n ↔ possible ids i (ForkSlots.capacity ids h T) d n) ∧
    (separatesAt (fun q : Question ids T => ForkExit.separates q B i h) d n ↔
      possible ids i (ForkSlots.capacity ids h T) d n) := by
  apply joint (ForkSlots.shrink s.toDomain l) l
  · intro es p
    obtain ⟨v,f⟩ := includes p
    exact ⟨p.2,(eitherBound s.toDomain l v).2 f⟩
  · exact fun r t => ForkExit.tested s.toDomain l t
  intro q p
  exact ⟨(ForkExit.positions s l p).1,ForkSlots.required s l p,
    fun b => ForkWeight.bound (q:=q) (h:=h) (B:=B) (z:=z) (j:=j) ⟨s,l,p,b⟩⟩

theorem cyclicPrice (s : Space ids B i h z j) (l : B≤T) :
    (decidesAt (allowed ids i h T) ids B i T d n ↔ possible ids i (ForkSlots.capacity ids h T+1) d n) ∧
    (separatesAt (fun q : Question ids T => ForkReturn.tests q B i h) d n ↔
      possible ids i (ForkSlots.capacity ids h T+1) d n) := by
  have u : Domain ids B i (ForkSlots.capacity ids h T+1) := {s.toDomain with slots:=by omega}
  apply joint u l
  · exact fun _ p => ⟨p.2,(eitherBound s.toDomain l p).1⟩
  · exact fun r t => testedAll s.toDomain l t
  intro q p
  have g := ForkReturn.restrict p
  exact ⟨(ForkExit.positions s l g).1,fullLower s l p,
    fun b => ForkReturn.bound (q:=q) (z:=z) (j:=j) ⟨s,l,g,b⟩ p⟩

#print axioms dagPrice
#print axioms cyclicPrice
end ForkPareto
end Envelope
