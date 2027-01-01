import RepeatWord
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

theorem fits (a : ids⊆w) : Over (Vis (visible ids) (make ids w T)) (trial ids T r) := by
  intro x p
  apply ForkLadder.over
  rcases List.mem_append.mp (trialMem.mp p) with u|u
  · exact List.mem_append_left _ u
  obtain ⟨y,v,rfl⟩ := List.mem_map.mp u
  exact List.mem_append_right _ (List.mem_map.mpr ⟨_,a v,rfl⟩)

theorem retained (g : Bound (visible ids) H T) (d : ids.Nodup) (a : ids⊆w) :
    maxima (J ids w T H) (trial ids T r)=ForkLadder.upper ids T := by
  classical
  have eq : maxima (J ids w T H) (trial ids T r)=maxima (J ids w T H) (ForkLadder.raw ids ids T) := by
    unfold maxima
    rw [distinctTrial d,noDup (distinct d d)]
    simp only [trialMem]
  rw [eq]
  unfold maxima
  rw [noDup (distinct d d),ForkLadder.raw,List.filter_append]
  refine Eq.trans (congrArg (fun z => z ++ _) (List.filter_eq_nil_iff.mpr ?_)) ?_
  · intro z p
    obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
    simp only [decide_eq_true_eq]
    intro h
    exact h (ForkLadder.code T (tip x)) (List.mem_append_right _ (List.mem_map.mpr ⟨_,v,rfl⟩))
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
    simp [ForkLadder.level] at this
    omega
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp b
  rcases age g t with e|e
  · exact ne (congrArg _ e)
  exact Nat.lt_irrefl _ e

#print axioms retained
end ForkRepeat
end Envelope
