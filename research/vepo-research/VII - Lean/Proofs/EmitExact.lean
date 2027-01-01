import EmitWalk
namespace Envelope
namespace EmitGraph
open AuditWalk Leaves
variable {es gs lo hi : Edges} {ids w : Word} {E : Extension} {x y z n c a K T B s : Nat} {H : Row}

theorem appendEdge (p : Prints E gs) (d : Starts ids E) (r : Recovers ids es E)
    (b : ClosedOld ids es E) (u : Path E (expose ids es) x y n)
    (e : (y,z)∈es++gs) : Path E (expose ids es) x z (n+1) := by
  induction u with
  | old t =>
    rcases List.mem_append.mp e with m|m
    · exact .old ⟨t.1,.step t.2 m⟩
    obtain ⟨f,g⟩ := (p _ _).mp m
    exact b _ t.1 _ _ t.2 f _ g
  | @self i f =>
    rcases List.mem_append.mp e with m|m
    · by_cases v : i∈ids
      · exact .old ⟨v,.step .start m⟩
      have g := r i f v z m
      apply Path.step f g
      exact (d i f v z g).elim (fun t => .old ⟨t,.start⟩) Path.self
    have g := ((p _ _).mp m).2
    by_cases v : i∈ids
    · exact b i v i 0 .start f z g
    apply Path.step f g
    exact (d i f v z g).elim (fun t => .old ⟨t,.start⟩) Path.self
  | step f m _ ih => exact .step f m (ih e)

theorem matchesLaw (p : Prints E gs) :
    Matches ids es E gs ↔ Starts ids E ∧ Recovers ids es E ∧ ClosedOld ids es E := by
  constructor
  · intro t
    refine ⟨?_,?_,?_⟩
    · intro x f v y e
      have u := (t x (.inr f) y 1).mp
        (.step .start (List.mem_append_right _ ((p _ _).mpr ⟨f,e⟩)))
      exact ((one u).resolve_left (fun j => v j.1)).2
    · intro x f v y e
      have u := (t x (.inr f) y 1).mp (.step .start (List.mem_append_left _ e))
      exact ((one u).resolve_left (fun j => v j.1)).1
    intro i j x n u f y e
    exact (t i (.inl j) y _).mp (.step (Interval.more (fun _ m => List.mem_append_left _ m) u)
      (List.mem_append_right _ ((p _ _).mpr ⟨f,e⟩)))
  rintro ⟨d,r,b⟩ x v y n
  refine ⟨?_,forward p⟩
  intro w
  induction w with
  | start => exact v.elim (fun i => .old ⟨i,.start⟩) Path.self
  | step _ e ih => exact appendEdge p d r b ih e

#print axioms matchesLaw
end EmitGraph
end Envelope
