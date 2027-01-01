import OldPadCore
namespace Envelope
namespace HistoryOldPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistoryMany HistoryLine
variable {F f : Nat → Nat} {A C D : Word}

theorem oldFrom (s : Separate I H E) (p : I b) (l : Linked E b A)
    (t : i∈A) (q : Reach (Path E H) i y) (z : y∉A) : Reach H b y := by
  induction A with
  | nil => simp at t
  | cons x xs ih =>
    rcases List.mem_cons.mp t with rfl|t
    · obtain ⟨_,r⟩ := q
      obtain ⟨_,a,_⟩ := (HistoryLine.toOld s p l z).mp r
      exact ⟨_,a⟩
    exact ih l.2.2 t (fun b => z (List.mem_cons_of_mem _ b))

theorem top (h : Bound I H B) (s : Separate I H E) (p : I b) (l : Linked E b (i::A))
    (a : (i::A).Nodup) (f : ∀ j∈i::A, B≤j) (o : Over I w) :
    i∈maxima (Path E H) ((i::A)++w) := by
  classical
  simp only [maxima,List.mem_filter,List.mem_eraseDups,decide_eq_true_eq]
  refine ⟨by simp,?_⟩
  rintro x t z ⟨_,u⟩
  have b := f i (by simp)
  rcases List.mem_append.mp t with t|t
  · have e := (List.mem_cons.mp t).resolve_left z
    exact (List.nodup_cons.mp a).1 (HistoryLine.highFrom h s p l.2.2 e u b)
  have := (h.row _ _ _ ((fromOld s (o _ t)).mp u)).2
  omega

theorem kill (r : UnitRows I H) (s : Separate I H E) (p : I b)
    (l : Linked E b (i::A)) (z : b∉i::A) :
    Reach (Path E H) i b := by
  exact ⟨_,(HistoryLine.toOld s p l z).mpr ⟨0,r.refl _ p,rfl⟩⟩

#print axioms oldFrom
#print axioms top
#print axioms kill
end HistoryOldPadding
end Envelope
