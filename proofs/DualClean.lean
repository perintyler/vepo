import DualCall
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem cleanMid (g : Bound (visible ids) H T) (u : x∈ids) :
    ¬Reach (Path (build ids w T) H) x (arm T x) ∧
      ¬Reach (Path (build ids w T) H) (arm T x) x := by
  have l := g.visible x u
  constructor
  · rintro ⟨_,v⟩
    have := (g.row _ _ _ ((fromOld (sep g late) u).mp v)).2
    unfold arm at this
    omega
  rintro ⟨_,p⟩
  have a := (viaArm g u).mp p
  unfold arm at a
  omega

theorem clean (g : Bound (visible ids) H T) (d : ids.Nodup) :
    Routed.Clean (build ids w T) H := by
  intro x u
  rcases parts.mp u with rfl|⟨a,v,rfl⟩|⟨a,v,rfl⟩|⟨a,v,rfl⟩
  · simp [build]
  · simp [armRow]
  · rw [midRow]
    have := g.visible _ v
    refine ⟨by simp [arm];omega,?_⟩
    intro y p z q ne
    simp at p q
    rcases p with rfl|rfl <;> rcases q with rfl|rfl
    · exact (ne rfl).elim
    · exact (cleanMid g v).1
    · exact (cleanMid g v).2
    exact (ne rfl).elim
  rw [topRow]
  refine ⟨ForkOne.inject (d.filter _) (by unfold mid;intros;omega),?_⟩
  intro y p z q ne
  obtain ⟨b,f,rfl⟩ := List.mem_map.mp p
  obtain ⟨c,_,rfl⟩ := List.mem_map.mp q
  rintro ⟨_,t⟩
  have k := highMid g (List.mem_filter.mp f).1 (by unfold mid;omega) t
  unfold mid arm at k
  unfold mid at ne
  omega

theorem distinctRows (d : ids.Nodup) (u : w.Nodup) : (nodes ids w T).Nodup := by
  rw [nodes,List.nodup_cons,List.nodup_append]
  refine ⟨?_,ForkOne.inject d (by unfold arm;intros;omega),distinct d u,?_⟩
  · simp [raw,upper,arm,mid,top]
    grind
  intro x p y q
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp p
  rcases List.mem_append.mp q with q|q
  · obtain ⟨_,_,rfl⟩ := List.mem_map.mp q
    unfold mid arm;omega
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp q
  unfold top arm;omega

#print axioms clean
#print axioms distinctRows
end ForkDual
end Envelope
