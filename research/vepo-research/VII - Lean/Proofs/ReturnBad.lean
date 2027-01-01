import ReturnRoute
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

variable (r : Route ids hs B i h T x y)
include r

theorem admits : allowed ids i h T (loop ids hs B i y) := by
  constructor
  · refine ⟨hs,r.budget,hidden ?_⟩
    intro a b e v
    rcases List.mem_append.mp e with e|e
    · exact List.mem_cons.mpr (.inl (RankedFork.edge.mp e).2.2)
    have := (endpoints e).2
    simp at this
    exact List.mem_cons_of_mem _ (this.resolve_right (fun p => v (p.symm ▸ r.right)))
  have t : Below (visible ids) T := fun _ v => Nat.lt_of_lt_of_le (r.low _ v) r.lowT
  refine ⟨t,?_⟩
  rintro a c n ⟨v,p⟩
  refine ⟨v,?_⟩
  rcases time r v p with ⟨e,_⟩|⟨g,_⟩
  · exact e ▸ t _ v
  rcases List.mem_cons.mp g with e|e
  · exact e.symm ▸ Nat.lt_of_lt_of_le r.lt r.lowT
  rcases List.mem_append.mp e with u|u
  · exact (atRank.mp (r.available u)).1
  exact (List.mem_singleton.mp u).symm ▸ t _ r.right

theorem apartUntil : Far ids (expose ids (loop ids hs B i y)) (hs.length+1) := by
  rintro a b u v d n ⟨_,p⟩
  rcases time r u p with ⟨e,_⟩|⟨g,_⟩
  · contradiction
  rcases List.mem_cons.mp g with e|e
  · exact (r.inv (e ▸ v)).elim
  rcases List.mem_append.mp e with f|f
  · exact ((atRank.mp (r.available f)).2.2 v).elim
  obtain rfl := List.mem_singleton.mp f
  exact (arrival r u p).resolve_left (fun e => d e.1)

theorem bad (s : Domain ids B i h) : ¬InClass ids B i (loop ids hs B i y) := by
  intro p
  have a := ((common unit s.many s.invisible s.pos).mp ((member s).mp p)).2
  have b : Walk (loop ids hs B i y) x i 1 :=
    .step .start (List.mem_append_left _ (RankedFork.edge.mpr ⟨r.lt,r.left,rfl⟩))
  exact a _ _ r.left r.right r.diff
    ⟨_,r.left,join b (endPath (u:=hs) (fun _ m => List.mem_append_right _ m))⟩

#print axioms admits
#print axioms apartUntil
#print axioms bad
end ForkReturn
end Envelope
