import ForkPanel
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

def Distinct (u w : Word) := ¬u.Perm w

theorem cleanBatch (d : ids.Nodup) (v : x∉ids) (t : 2≤k) :
    (batch x ids k).Pairwise Distinct := by
  rw [batch,List.pairwise_append]
  refine ⟨?_,?_,?_⟩
  · rw [List.pairwise_map]
    apply d.imp_of_mem
    intro y z m l e p
    have a := (supports (x:=x) (y:=y) t).mpr (Or.inr rfl)
    rcases (supports t).mp (p.mem_iff.mp a) with rfl|rfl <;> contradiction
  · split
    · simp
    rw [List.pairwise_map]
    apply d.imp_of_mem
    intro y z m l e p
    have a := (supports (x:=y) (y:=x) t).mpr (Or.inl rfl)
    rcases (supports t).mp (p.mem_iff.mp a) with rfl|rfl <;> contradiction
  intro a m b l e
  split at l
  · contradiction
  obtain ⟨y,u,rfl⟩ := List.mem_map.mp m
  obtain ⟨z,h,rfl⟩ := List.mem_map.mp l
  have p := e.count_eq x
  have b : y≠x := by grind
  have c : z≠x := by grind
  simp [ask,ForkClass.probe,List.count_replicate,b,c] at p
  omega

theorem clean (d : ids.Nodup) (t : 2≤k) : (panel k ids).Pairwise Distinct := by
  induction ids with
  | nil => simp [panel]
  | cons x ids ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp d
    rw [panel,List.pairwise_append]
    refine ⟨cleanBatch b a t,ih b,?_⟩
    intro u m w l p
    have z : x∈u := by
      rcases inside.mp m with ⟨_,_,rfl⟩|⟨_,_,_,rfl⟩
      · exact List.mem_cons_self
      exact (supports t).mpr (.inr rfl)
    obtain ⟨y,h,j,r,_,rfl⟩ := typed b l
    rcases (supports t).mp (p.mem_iff.mp z) with rfl|rfl <;> contradiction

theorem cheap {us vs : List Word} (d : us.Pairwise Distinct)
    (b : ∀ u∈us, ∃ v∈vs, v.Perm u) : us.length≤vs.length := by
  induction us generalizing vs with
  | nil => simp
  | cons u us ih =>
    obtain ⟨f,g⟩ := List.pairwise_cons.mp d
    obtain ⟨v,l,p⟩ := b u List.mem_cons_self
    have h : ∀ w∈us, ∃ z∈vs.erase v, z.Perm w := by
      intro w m
      obtain ⟨z,r,q⟩ := b w (List.mem_cons_of_mem _ m)
      have e : z≠v := by
        rintro rfl
        exact f w m (p.symm.trans q)
      exact ⟨z,(List.mem_erase_of_ne e).mpr r,q⟩
    have := ih g h
    rw [List.length_erase_of_mem l] at this
    have : 0<vs.length := List.length_pos_of_mem l
    simp only [List.length_cons]
    omega

#print axioms clean
#print axioms cheap
end ForkHorizon
end Envelope
