import DualLegal
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem distinct (d : ids.Nodup) (u : w.Nodup) : (raw ids w T).Nodup := by
  rw [raw,upper,List.nodup_append]
  refine ⟨ForkOne.inject d (by unfold mid;intros;omega),
    ForkOne.inject u (by unfold top;intros;omega),?_⟩
  intro x p y q
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp p
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp q
  unfold mid top
  omega

theorem dominates (a : x∈ids) (p : y∈w) (d : x≠y) :
    Path (build ids w T) H (top T y) (mid T x) 1 := by
  apply Path.step (freshTop p) _ (.self (freshMid a))
  rw [topRow]
  exact List.mem_map.mpr ⟨_,by simp [a,d],rfl⟩

theorem cut (g : Bound (visible ids) H T) (m : Many (visible ids))
    (d : ids.Nodup) (a : ids⊆w) (u : w.Nodup) :
    maxima (Path (build ids w T) H) (raw ids w T)=upper w T := by
  classical
  unfold maxima
  rw [noDup (distinct d u),raw,List.filter_append]
  refine Eq.trans (congrArg (fun z => z ++ _) (List.filter_eq_nil_iff.mpr ?_)) ?_
  ·
      intro z p
      obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
      obtain ⟨y,l,b⟩ := RankedFork.other m x
      simp only [decide_eq_true_eq]
      intro h
      exact h (top T y) (List.mem_append_right _ (List.mem_map.mpr ⟨_,a l,rfl⟩))
        (by unfold top mid;omega) ⟨_,dominates v (a l) b⟩
  rw [List.nil_append]
  apply List.filter_eq_self.mpr
  intro y p
  apply decide_eq_true
  rintro x _ ne ⟨_,v⟩
  exact ne (Attached.stranded g late (fringe g.visible p) v)

#print axioms cut
end ForkDual
end Envelope
