import LadderReach
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem distinct (d : ids.Nodup) (u : w.Nodup) : (raw ids w T).Nodup := by
  rw [raw,upper,middle,List.nodup_append]
  refine ⟨ForkOne.inject d (by simp),ForkOne.inject u (by simp),?_⟩
  intro x p y q
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp p
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp q
  simp

theorem over : Over (Vis (visible ids) (make ids w T)) (raw ids w T) := by
  intro x p
  right
  rcases List.mem_append.mp p with p|p
  · obtain ⟨y,v,rfl⟩ := List.mem_map.mp p
    simp [labels,v]
  obtain ⟨y,v,rfl⟩ := List.mem_map.mp p
  simp [labels,v]

theorem cut (g : Bound (visible ids) H T)
    (d : ids.Nodup) (a : ids⊆w) (u : w.Nodup) :
    maxima (J ids w T H) (raw ids w T)=upper w T := by
  classical
  unfold maxima
  rw [noDup (distinct d u),raw,List.filter_append]
  refine Eq.trans (congrArg (fun z => z ++ _) (List.filter_eq_nil_iff.mpr ?_)) ?_
  · intro z p
    obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
    simp only [decide_eq_true_eq]
    intro h
    exact h (code T (tip x)) (List.mem_append_right _ (List.mem_map.mpr ⟨_,a v,rfl⟩))
      (by simp) ⟨_,reaches v (a v)⟩
  rw [List.nil_append]
  apply List.filter_eq_self.mpr
  intro y p
  obtain ⟨z,hz,rfl⟩ := List.mem_map.mp p
  apply decide_eq_true
  rintro x v ne ⟨_,t⟩
  rcases List.mem_append.mp v with b|b
  · obtain ⟨_,_,rfl⟩ := List.mem_map.mp b
    have := age g t
    simp [level] at this
    omega
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp b
  rcases age g t with e|e
  · exact ne (congrArg _ e)
  exact Nat.lt_irrefl _ e

#print axioms cut
end ForkLadder
end Envelope
