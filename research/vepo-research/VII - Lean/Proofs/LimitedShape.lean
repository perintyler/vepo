import LimitedPlan
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

theorem shortLaw (t : 2≤k) : (ask x y k).all (short i h k)=true ↔
    short i h k x=true ∧ short i h k y=true := by
  rw [List.all_eq_true]
  simp only [ask,supports t]
  grind

theorem long (e : w∈(panel k ids).filter fun w => !w.all (short i h k)) : 2≠k := by
  rintro rfl
  simp [short] at e

theorem shaped (d : ids.Nodup) (t : 2≤k) (e : w∈schedule ids i h k) :
    ∃ x∈ids, ∃ y∈ids, x≠y ∧ ask x y (span i h k x y)=w := by
  rcases List.mem_append.mp e with p|p
  · obtain ⟨x,u,y,v,a,rfl⟩ := typed (d.filter _) p
    obtain ⟨u1,u2⟩ := List.mem_filter.mp u
    obtain ⟨v1,v2⟩ := List.mem_filter.mp v
    exact ⟨x,u1,y,v1,a,by simp [span,u2,v2]⟩
  obtain ⟨q,z⟩ := List.mem_filter.mp p
  obtain ⟨x,u,y,v,a,rfl⟩ := typed d q
  have r : ¬(short i h k x && short i h k y)=true := by
    rw [Bool.and_eq_true,←shortLaw t]
    simpa using z
  exact ⟨x,u,y,v,a,by simp [span,r]⟩

theorem unique (d : ids.Nodup) (t : 2≤k) :
    (schedule ids i h k).Pairwise Distinct := by
  rw [schedule,List.pairwise_append]
  refine ⟨clean (d.filter _) (Nat.le_refl _),(clean d t).filter _,?_⟩
  intro u a v b p
  have f := long b
  obtain ⟨_,_,_,_,_,rfl⟩ := typed (d.filter _) a
  obtain ⟨_,_,_,_,_,rfl⟩ := typed d (List.mem_filter.mp b).1
  exact f ((size (Nat.le_refl 2)).symm.trans (p.length_eq.trans (size t)))

#print axioms shaped
#print axioms unique
end ForkLimited
end Envelope
