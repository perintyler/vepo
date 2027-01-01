import ParetoNeed
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

def verdict (ids w : Word) (T i r : Nat) (H : Row) :=
  let R := J ids w T H
  let xs := inputs ids T r
  Picks R xs i ∧ Picks R (maxima R xs) i

theorem law (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : tops ids T r⊆w) (l : ids.length+r≤w.length) :
    verdict ids w T i r H ↔ Through (visible ids) H (row (visible ids) B i) (ids.length+r+1) := by
  have := ForkPool.many s.many
  simp only [verdict,retained g s.clean a]
  rw [ForkClass.criterion e s.many s.invisible s.pos (by omega)]
  constructor
  · rintro ⟨p,q⟩
    obtain ⟨f,t⟩ := must g e s.invisible b a s.clean p
    exact ⟨shared (shrink a) g e s.invisible b t q,f⟩
  rintro ⟨f,z⟩
  exact ⟨⟨by simp [inputs,ForkLadder.raw,middle,ForkLadder.upper];omega,_,rawBest g e s b a l f z⟩,
    reduced g e s b a l f z⟩

theorem tagged : tops ids T (more ids i k)⊆marks ids T i k := by
  intro x t
  rcases inTops.mp t with u|⟨p,rfl⟩
  · exact List.mem_append_left _ u
  apply List.mem_append_right
  apply List.mem_range'_1.mpr
  unfold more ForkLadder.width at p
  omega

theorem sufficesAt (s : Domain ids B i k) (l : B≤T)
    (g : Bound (visible ids) (expose ids es) T) (p : detects ids es i k) :
    verdict ids (marks ids T i k) T i (more ids i k) (expose ids es) ↔ InClass ids B i es := by
  obtain ⟨_,a,b⟩ := ForkRepeat.params s l
  have := ForkPool.many s.many
  rw [law g unit s (Nat.lt_of_lt_of_le s.pos l) tagged (Nat.le_of_eq a),b]
  constructor
  · intro t
    obtain ⟨f,z⟩ := (ForkClass.criterion unit s.many s.invisible s.pos (by omega)).mp t
    apply ((exactCondition s).mpr p).mp
    refine ⟨f,?_⟩
    intro x y u v d n r
    have j := z _ _ u v d n r
    unfold Before ForkLadder.width ForkLadder.depth at j
    split at j
    · rename_i m
      have := earlyLaw.mp m _ v
      omega
    omega
  exact fun t w o r _ => (member s).mp t w o r

#print axioms law
#print axioms tagged
#print axioms sufficesAt
end ForkPareto
end Envelope
