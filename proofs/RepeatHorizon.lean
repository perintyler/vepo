import RepeatNeeded
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

def verdict (ids w : Word) (T i r : Nat) (H : Row) :=
  let R := J ids w T H
  let xs := trial ids T r
  Picks R xs i ∧ Picks R (maxima R xs) i

theorem horizon (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) (l : ids.length+r≤w.length) :
    verdict ids w T i r H ↔ Through (visible ids) H (row (visible ids) B i) (ids.length+r+1) := by
  have := ForkPool.many s.many
  simp only [verdict,retained g s.clean a]
  rw [ForkClass.criterion e s.many s.invisible s.pos (by omega)]
  constructor
  · rintro ⟨p,q⟩
    obtain ⟨f,t⟩ := must g e s.invisible b a s.clean p
    exact ⟨shared a g e s.invisible b t q,f⟩
  rintro ⟨f,z⟩
  have len : ids.length≤(trial ids T r).length := by
    rw [trial,List.length_append,ForkLadder.upper,List.length_map];omega
  exact ⟨⟨by omega,_,bestRaw g e s b a l f z⟩,
    by simp [ForkLadder.upper];omega,_,bestTop g e s b a l f z⟩

def more (ids : Word) (i h : Nat) := ForkLadder.width ids i h-ids.length
def marks (ids : Word) (T i h : Nat) := tags ids T (ForkLadder.depth ids i h)

theorem params (s : Domain ids B i h) (l : B≤T) :
    ids⊆marks ids T i h ∧ ids.length+more ids i h=(marks ids T i h).length ∧
      ids.length+more ids i h=ForkLadder.width ids i h := by
  have b : Below (visible ids) T := fun _ v => Nat.lt_of_lt_of_le (s.low _ v) l
  obtain ⟨a,_,e⟩ := tagsLaw (k:=ForkLadder.depth ids i h) s.clean b
  exact ⟨a,by rw [marks,e,more,ForkLadder.width];omega,by rw [more,ForkLadder.width];omega⟩

theorem classify (g : Bound (visible ids) (expose ids es) T)
    (s : Domain ids B i h) (l : B≤T) (v : Fits ids es i h) :
    verdict ids (marks ids T i h) T i (more ids i h) (expose ids es) ↔ InClass ids B i es := by
  obtain ⟨a,t,e⟩ := params s l
  rw [horizon g unit s (Nat.lt_of_lt_of_le s.pos l) a (Nat.le_of_eq t),e,member s]
  exact ForkLadder.sufficient s v

#print axioms horizon
#print axioms classify
end ForkRepeat
end Envelope
