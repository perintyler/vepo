import OldPadRoute
namespace Envelope
namespace HistoryOldPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistoryMany HistoryLine
variable {F f : Nat → Nat} {A C D : Word}

theorem maximalOld (h : Bound I H B) (r : UnitRows I H) (s : Separate I H E)
    (p : b∈w) (l : Linked E b (i::A)) (f : ∀ j∈i::A, B≤j) (o : Over I w)
    (q : y∈w) :
    y∈maxima (Path E H) ((i::A)++w) ↔ y∈maxima H w ∧ y≠b := by
  classical
  have outside : ∀ x∈w, x∉i::A := by
    intro x a m
    exact Nat.not_le_of_gt (h.visible _ (o _ a)) (f _ m)
  simp only [maxima,List.mem_filter,List.mem_eraseDups,decide_eq_true_eq]
  constructor
  · rintro ⟨_,t⟩
    refine ⟨⟨q,?_⟩,?_⟩
    · rintro x a z ⟨_,b⟩
      exact t _ (List.mem_append_right _ a) z ⟨_,.old b⟩
    intro e
    subst y
    exact t i (by simp) (fun e => outside _ p (by simp [e]))
      (kill r s (o _ p) l (outside _ p))
  rintro ⟨⟨_,t⟩,z⟩
  refine ⟨List.mem_append_right _ q,?_⟩
  intro x m e a
  rcases List.mem_append.mp m with m|m
  · exact t b p (Ne.symm z) (oldFrom s (o _ p) l m a (outside _ q))
  obtain ⟨_,u⟩ := a
  exact t x m e ⟨_,(fromOld s (o _ m)).mp u⟩

theorem below (l : Linked E b (i::A)) (z : y≠i)
    (m : y∈maxima (Path E H) ((i::A)++w)) : y∈w := by
  classical
  obtain ⟨p,q⟩ := List.mem_filter.mp m
  refine (List.mem_append.mp (List.mem_eraseDups.mp p)).resolve_left ?_
  intro a
  exact of_decide_eq_true q i (by simp) (Ne.symm z) (HistoryLine.hit l a)

#print axioms maximalOld
#print axioms below
end HistoryOldPadding
end Envelope
