import ParetoInput
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

theorem fits (a : tops ids T r⊆w) : inputs ids T r⊆ForkLadder.raw ids w T := by
  intro x v
  rcases List.mem_append.mp v with h|h
  · exact List.mem_append_left _ h
  obtain ⟨y,t,rfl⟩ := List.mem_map.mp h
  exact List.mem_append_right _ (List.mem_map.mpr ⟨_,a t,rfl⟩)

theorem shrink (a : tops ids T r⊆w) : tops ids T (min r 1)⊆w := by
  intro y v
  apply a
  rw [inTops] at v ⊢
  exact v.imp_right fun h => ⟨by omega,h.2⟩

theorem retained (g : Bound (visible ids) H T) (d : ids.Nodup) (a : tops ids T r⊆w) :
    maxima (J ids w T H) (inputs ids T r)=ForkLadder.upper (tops ids T (min r 1)) T := by
  have s := shrink a
  classical
  unfold maxima
  rw [erase g.visible d]
  simp only [sameSet (r:=r)]
  rw [inputs,ForkLadder.raw,List.filter_append]
  refine Eq.trans (congrArg (fun z => z ++ _) (List.filter_eq_nil_iff.mpr ?_)) ?_
  · intro z p
    obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
    simp only [decide_eq_true_eq]
    intro h
    exact h (ForkLadder.code T (tip x)) (List.mem_append_right _ (List.mem_map.mpr ⟨_,topPart v,rfl⟩))
      (by simp) ⟨_,reaches v (s (topPart v))⟩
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

#print axioms fits
#print axioms retained
end ForkPareto
end Envelope
