import ReturnBad
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

variable (r : Route ids hs B i h T x y)
include r

theorem links : Direct (visible ids) (expose ids (loop ids hs B i y)) i := by
  have first : ∀ a∈ids, ∀ c, Walk (loop ids hs B i y) a c 1 → c=i := by
    intro a u c p
    rcases time r u p with ⟨_,e⟩|⟨_,e⟩
    · contradiction
    apply Classical.byContradiction
    intro z
    have d := Ne.symm z
    simp [List.idxOf_cons,d] at e
  exact ⟨fun _ u => ⟨u,.step .start (List.mem_append_left _ (RankedFork.edge.mpr ⟨r.lt,u,rfl⟩))⟩,
    fun _ _ u _ _ _ _ p _ => Nat.le_of_eq (first _ u _ p.2).symm⟩

theorem falsePositive (s : Domain ids B i h) :
    clear ids (loop ids hs B i y) i (hs.length+1) ∧
    ¬InClass ids B i (loop ids hs B i y) :=
  ⟨⟨links r,apartUntil r⟩,bad r s⟩

theorem gain (s : Domain ids B i h) :
    ForkPool.sub (ForkExit.base q B i) (alt q hs B i i y) := by
  apply monotone
  rw [model (world s)]
  rintro c a n ⟨v,⟨rfl,rfl⟩|⟨_,rfl,rfl⟩⟩
  · exact ⟨v,.start⟩
  exact (links r).1 _ v

#print axioms falsePositive
#print axioms gain
end ForkReturn
end Envelope
