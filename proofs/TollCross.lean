import TollMax
namespace Envelope
namespace ForkToll
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkExit
variable {A : Row} {q : Question ids T}

abbrev cross (ids : Word) (x y B i k : Nat) := exampleGraph ids x y i B k false
abbrev wide (q : Question ids T) (x y B i k : Nat) := Path q.ext (expose ids (cross ids x y B i k))

theorem greater (s : Domain ids B i h) :
    ForkPool.sub (ForkExit.base q B i) (wide q x y B i k) := by
  apply monotone
  rw [model (world s)]
  rintro c a n ⟨v,⟨rfl,rfl⟩|⟨_,rfl,rfl⟩⟩
  · exact ⟨v,.start⟩
  exact ⟨v,.step .start (ForkHorizon.edge.mpr (.inl ⟨v,rfl⟩))⟩

theorem limited (g : Setup ids x y i B) (l : B+k≤T) :
    Bound (visible ids) (expose ids (cross ids x y B i k)) T := by
  have small : Below (visible ids) T := fun a v => Nat.lt_of_lt_of_le (g.low _ v) (by omega)
  refine ⟨small,?_⟩
  rintro a c n ⟨v,r⟩
  refine ⟨v,?_⟩
  cases r with
  | start => exact small _ v
  | step _ e =>
    by_cases u : c∈ids
    · exact small _ u
    have := cover g _ _ e u
    have := g.lt
    simp only [List.mem_cons,List.mem_range'_1] at *
    omega

theorem bad (s : Domain ids B i h) (g : Setup ids x y i B) :
    ¬InClass ids B i (cross ids x y B i k) := by
  intro p
  have a := ((common unit s.many s.invisible s.pos).mp ((member s).mp p)).2
  exact a _ _ g.left g.right g.diff ⟨_,g.left,distance g⟩

theorem shift (s : Space ids B i h z j) (g : Setup ids x y i B)
    (l : B+k≤T) (t : k<h) (p : ForkExit.separates q B i h) :
    ¬Exact (ForkExit.base q B i) (wide q x y B i k) q.word ∨
    ¬Exact (ForkExit.base q B i) (wide q x y B i k) (ForkExit.kept q B i) := by
  have f : Fits ids (cross ids x y B i k) i h :=
    ⟨acyclic g,_,by simpa using t,cover g⟩
  have b := limited g l
  have e := p _ (show admissible ids i h T (prune ids (cross ids x y B i k)) from
    ⟨sized f,by rw [preserved];exact b⟩)
  have r : ¬InClass ids B i (prune ids (cross ids x y B i k)) := by
    rw [member s.toDomain,preserved,←member s.toDomain]
    exact bad s.toDomain g
  specialize e r
  rw [preserved] at e
  apply Classical.byContradiction
  intro a
  exact e ⟨(stable s (by omega) p b (greater s.toDomain)).symm,
    Classical.byContradiction fun d => a (.inl d),
    Classical.byContradiction fun d => a (.inr d)⟩

#print axioms limited
#print axioms shift
end ForkToll
end Envelope
