import TollMiss
namespace Envelope
namespace ForkToll
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkExit
variable {A : Row} {q : Question ids T}

def bonus (i y : Nat) := if i<y then 1 else 0

theorem needed (s : Space ids B i h z j) (g : Setup ids x y i B) (l : B+k≤T)
    (e : ¬Exact (ForkExit.base q B i) (wide q x y B i k) w) :
    (misses (ForkExit.base q B i) i y w).length+k+bonus i y≤w.length := by
  obtain ⟨n,b,u⟩ := endpoint s.toDomain g l e
  obtain ⟨m,v,_,r⟩ := account s g l b.1
  have a := r.resolve_left u
  have t := b.2 _ _ (sumCol (greater s.toDomain _) v)
  unfold Before at t
  unfold bonus
  split <;> omega

theorem lengthBound (s : Space ids B i h z j) (g : Setup ids x y i B)
    (l : B+k≤T) (t : k<h) (p : ForkExit.separates q B i h) :
    ids.length+max ids.length (k+bonus i y)≤q.word.length := by
  have r : B≤T := by omega
  obtain ⟨a,b⟩ := counts s r p
  have c := (positions s r p).2
  rcases shift s g l t p with e|e
  · have := needed s g l e
    have := enoughRaw s r p g.right
    omega
  have := needed s g l e
  have := enoughKept s r p y
  omega

theorem limit (s : Space ids B i h z j) (l : B≤T)
    (y : Nat) (v : y∈ids) (p : ForkExit.separates q B i h) :
    ids.length+max ids.length (min (h-1) (T-B)+bonus i y)≤q.word.length := by
  obtain ⟨x,w,d,_⟩ := outside s y y
  have := s.slots
  exact lengthBound s ⟨s.low,s.pos,s.invisible,w,v,d⟩ (by omega) (by omega) p

#print axioms needed
#print axioms lengthBound
#print axioms limit
end ForkToll
end Envelope
