import LadderWin
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

def early (ids : Word) (i : Nat) := ids.all fun x => x<i
def depth (ids : Word) (i h : Nat) := if early ids i then h-1 else h
def width (ids : Word) (i h : Nat) := max ids.length (depth ids i h)

theorem earlyLaw : early ids i=true ↔ Last ids i := by
  simp [early,Last]

theorem sufficient (s : Domain ids B i h) (r : Fits ids es i h) :
    Sufficient ids es B i (width ids i h+1) := by
  obtain ⟨a,hs,v,f⟩ := r
  have := ForkPool.many s.many
  apply dag s.many (world s) f a
  unfold width depth
  split
  · rename_i k
    exact ⟨by omega,.inr ⟨earlyLaw.mp k,by omega⟩⟩
  exact ⟨by omega,.inl (by omega)⟩

theorem classify (s : Domain ids B i h) (l : B≤T) (r : Fits ids es i h)
    (g : Bound (visible ids) (expose ids es) T) :
    test ids (tags ids T (depth ids i h)) T i (expose ids es) ↔ InClass ids B i es := by
  obtain ⟨a,u,t⟩ := tagsLaw (k:=depth ids i h) s.clean g.visible
  rw [both g unit s (Nat.lt_of_lt_of_le s.pos l) a u,t,member s]
  exact sufficient s r

theorem required (s : Space ids B i h z j) (l : B+(h-1)≤T)
    {q : Question ids T} (p : ForkExit.separates q B i h) :
    ids.length+width ids i h≤q.word.length := by
  have b : B≤T := by omega
  have t : ∀ y∈ids, ids.length+max ids.length (h-1+ForkToll.bonus i y)≤q.word.length := by
    intro y v
    have a := ForkToll.limit s b y v p
    rwa [Nat.min_eq_left (show h-1≤T-B by omega)] at a
  unfold width depth
  split
  · have := t z s.three.1
    omega
  rename_i f
  have v : ∃ x∈ids, i<x := by
    apply Classical.byContradiction
    intro a
    apply f
    rw [earlyLaw]
    intro x u
    have d : i≠x := fun e => s.invisible (e.symm ▸ u)
    exact Nat.lt_of_not_ge fun q => a ⟨x,u,by omega⟩
  obtain ⟨x,u,d⟩ := v
  have a := t x u
  have := s.slots
  rw [ForkToll.bonus,ite_eq_left d] at a
  omega

#print axioms sufficient
#print axioms classify
#print axioms required
end ForkLadder
end Envelope
