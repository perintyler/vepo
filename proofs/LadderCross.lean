import LadderSlot
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem fallback (e : UnitRows (visible ids) H) (d : ids.Nodup) (v : y∈ids) :
    ∃ m, Sum (J ids w T H) (middle ids T) y m ∧ m+2=ids.length*2+1 := by
  apply specialSum (f:=fun x => code T (mid x)) d v
  · exact step (by simp [labels,v]) List.mem_cons_self (.old (e.refl y v))
  intro x u f
  exact step (by simp [labels,u]) (by simp [parents])
    (step (r:=helper x) (by simp [labels,u]) (by simp [parents,v,Ne.symm f]) (.old (e.refl y v)))

theorem crossing (e : UnitRows (visible ids) H) (d : ids.Nodup)
    (a : ids⊆w) (u : w.Nodup)
    (p : Best (J ids w T H) (raw ids w T) i ((raw ids w T).length*2)) :
    Limit (visible ids) H i (w.length+1) := by
  intro x y f v k n h
  obtain ⟨m,t,z⟩ := fallback (w:=w) (T:=T) e d v
  have r := addTop (T:=T) (across e f v k h u (a v)) (List.Subset.refl w)
  have q := p.2 y (m+(n+w.length)) (Residual.sumAppend.mpr ⟨_,_,t,r,rfl⟩)
  simp only [raw,middle,upper,List.length_append,List.length_map,Before] at q
  unfold Before
  omega

def test (ids w : Word) (T i : Nat) (H : Row) :=
  let R := J ids w T H
  let xs := raw ids w T
  Picks R xs i ∧ Picks R (maxima R xs) i

theorem necessary (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w) (u : w.Nodup)
    (p : test ids w T i H) :
    Through (visible ids) H (row (visible ids) B i) (w.length+1) := by
  have := s.clean.length_le_of_subset a
  have := ForkPool.many s.many
  obtain ⟨r,t⟩ := p
  rw [cut g s.clean a u] at t
  obtain ⟨v,d⟩ := force g e s.invisible b r
  exact (ForkClass.criterion e s.many s.invisible s.pos (by omega)).mpr
    ⟨direct g e s.invisible b d t,crossing e s.clean a u v⟩

#print axioms fallback
#print axioms crossing
#print axioms necessary
end ForkLadder
end Envelope
