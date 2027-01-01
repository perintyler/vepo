import GateWinner
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

open Prune

theorem narrow : Narrow (build T δ w) 2 := by
  intro x _
  simp only [build]
  split
  · simp
  split <;> simp

theorem prior (h : Bound I H T) (o : Over I w) (f : (build T δ w).fresh x)
    (m : y∈(build T δ w).parents x) : y<base T δ := by
  by_cases k : x<base T δ
  · simp only [build,ite_eq_left k] at m
    split at m <;> simp at m
    omega
  have a := f.2
  obtain ⟨j,l,rfl⟩ : ∃ j, j<w.length ∧ x=base T δ+j := ⟨x-base T δ,by omega,by omega⟩
  rw [parents l] at m
  simp at m
  rcases m with rfl|rfl
  · exact lower h (o _ (List.getElem_mem l))
  exact before _

theorem fringe (h : Bound I H T) (o : Over I w) (a : x∈ports T δ w) :
    Attached.fringe (build T δ w) x := by
  obtain ⟨j,r,rfl⟩ := index.mp a
  exact ⟨fresh r,fun y f p => Nat.not_le_of_gt (prior h o f p) (Nat.le_add_right _ _)⟩

theorem fixed (h : Bound I H T) (o : Over I w) :
    maxima (Path (build T δ w) H) (ports T δ w)=ports T δ w := by
  classical
  have u : (ports T δ w).Nodup := List.nodup_range' 1
  unfold maxima
  rw [noDup u]
  apply List.filter_eq_self.mpr
  intro y m
  apply decide_eq_true
  rintro x _ ne ⟨_,p⟩
  exact ne (Attached.stranded h late (fringe h o m) p)

theorem clean (h : Bound I H T) (o : Over I w) : Routed.Clean (build T δ w) H := by
  intro x f
  by_cases k : x<base T δ
  · simp only [build,ite_eq_left k]
    split <;> simp
  have a := f.2
  obtain ⟨j,l,rfl⟩ : ∃ j, j<w.length ∧ x=base T δ+j := ⟨x-base T δ,by omega,by omega⟩
  have v := o _ (List.getElem_mem l)
  have b := h.visible _ v
  rw [parents l]
  refine ⟨by simp;omega,?_⟩
  intro y p z q ne
  simp at p q
  rintro ⟨n,r⟩
  rcases p with rfl|rfl <;> rcases q with rfl|rfl
  · exact ne rfl
  · have := (h.row _ _ _ ((fromOld (sep h late) v).mp r)).2
    omega
  · have := ((chain h (Nat.le_add_right T _) (before j)).mp r).1
    omega
  exact ne rfl

#print axioms fixed
#print axioms clean
end ForkGate
end Envelope
