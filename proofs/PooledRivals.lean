import PooledModels
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open ForkLoss ForkHorizon ForkLimited

theorem trap (s : Space ids B i h x j) :
    Trap (expose ids (dropEdge ids i x)) (expose ids (graph ids B i))
      (expose ids (addEdges ids B i x j)) i j := by
  rw [model (world s.toDomain)]
  constructor
  · rintro c a n ⟨v,p⟩
    refine ⟨v,?_⟩
    exact (path s left p).imp_right fun ⟨e,u⟩ => ⟨s.pos,(removed.mp e).2.2,u⟩
  · rintro c a n ⟨v,⟨rfl,rfl⟩|⟨r,rfl,rfl⟩⟩
    · exact ⟨v,.start⟩
    exact ⟨v,.step .start (added.mpr (.inl ⟨r,v,rfl⟩))⟩
  · rintro c d a n ⟨v,⟨rfl,rfl⟩|⟨_,e,_⟩⟩
    · exact ⟨v,.start⟩
    exact (d e).elim
  · rintro c d a n ⟨v,p⟩
    refine ⟨v,?_⟩
    rcases path s right p with z|⟨e,rfl⟩
    · exact .inl z
    rcases added.mp e with ⟨r,_,u⟩|⟨_,_,u⟩
    · exact .inr ⟨r,u,rfl⟩
    exact (d u).elim
  rintro a n ⟨v,p⟩
  rcases path s right p with ⟨e,_⟩|⟨e,rfl⟩
  · exact (s.free (e ▸ v)).elim
  rcases added.mp e with ⟨_,_,e⟩|⟨_,d,_⟩
  · exact (Nat.ne_of_lt s.early e).elim
  exact ⟨v,.step .start (removed.mpr ⟨v,d,rfl⟩)⟩

theorem rejectLeft (s : Space ids B i h x j) :
    ¬InClass ids B i (dropEdge ids i x) := by
  intro a
  have d := ((common unit s.many s.invisible s.pos).mp ((member s.toDomain).mp a)).1
  have e := (d.1 x s.three.1).2
  rcases path s left e with ⟨_,z⟩|⟨t,_⟩
  · contradiction
  exact (removed.mp t).2.1 rfl

theorem rejectRight (s : Space ids B i h x j) :
    ¬InClass ids B i (addEdges ids B i x j) := by
  intro a
  have d := ((common unit s.many s.invisible s.pos).mp ((member s.toDomain).mp a)).1
  obtain ⟨u,v,y,b,f,g,t⟩ := s.three.2
  exact Nat.not_le_of_gt s.early (d.2 u y v b t j s.free
    ⟨v,.step .start (added.mpr (.inr ⟨v,f,rfl⟩))⟩
    ⟨b,.step .start (added.mpr (.inr ⟨b,g,rfl⟩))⟩)

#print axioms trap
#print axioms rejectLeft
#print axioms rejectRight
end ForkPool
end Envelope
