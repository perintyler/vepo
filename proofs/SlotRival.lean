import SlotRoad
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

variable (r : Route ids hs B i h T x y)
include r

theorem dagRoad : Acyclic (road ids hs B i x y) := by
  intro a n p
  by_cases t : a=i
  · subst a
    suffices e : ∀ z k, Walk (road ids hs B i x y) i z k → z=i ∧ k=0 from (e _ _ p).2
    intro z k v
    induction v with
    | start => exact ⟨rfl,rfl⟩
    | step _ w ih => exact (noExit r (ih.1 ▸ w)).elim
  have := exactLength r t p
  omega

theorem smallRoad : Small ids (road ids hs B i x y) i h := by
  refine ⟨dagRoad r,hs,r.budget,?_,?_⟩
  · intro a b e v
    rcases List.mem_append.mp e with e|e
    · exact List.mem_cons.mpr (.inl (RankedFork.edge.mp e).2.2)
    have := (endpoints e).2
    simp at this
    exact List.mem_cons_of_mem _ (this.resolve_right (fun p => v (p.symm ▸ r.right)))
  intro a b e v
  rcases List.mem_append.mp e with e|e
  · exact (v (RankedFork.edge.mp e).2.1).elim
  have := (endpoints e).1
  simp at this
  rcases this with e|e|e
  · exact (v (e.symm ▸ r.left)).elim
  · exact List.mem_cons_of_mem _ e
  exact (v (e.symm ▸ r.right)).elim

theorem boundRoad : Bound (visible ids) (expose ids (road ids hs B i x y)) T := by
  have t : Below (visible ids) T := fun _ v => Nat.lt_of_lt_of_le (r.low _ v) r.lowT
  refine ⟨t,?_⟩
  rintro a c n ⟨v,p⟩
  refine ⟨v,?_⟩
  by_cases f : c=i
  · exact f.symm ▸ Nat.lt_of_lt_of_le r.lt r.lowT
  by_cases d : a=c
  · exact d ▸ t _ v
  rcases List.mem_append.mp (origin r v f p d).2.1 with u|u
  · exact (atRank.mp (r.available u)).1
  exact (List.mem_singleton.mp u).symm ▸ t _ r.right

theorem badRoad (s : Domain ids B i h) : ¬InClass ids B i (road ids hs B i x y) := by
  intro p
  have a := ((common unit s.many s.invisible s.pos).mp ((member s).mp p)).2
  exact a _ _ r.left r.right r.diff
    ⟨_,r.left,endPath (u:=hs) (fun _ m => List.mem_append_right _ m)⟩

#print axioms smallRoad
#print axioms boundRoad
#print axioms badRoad
end ForkSlots
end Envelope
