import ProbeWire
namespace Envelope
namespace HistoryProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact
variable {on detour : Bool}

theorem signal (m : Mixed w) (on : Bool) :
    Picks (Path (setup w) (path true on)) (binary w).query 1 ↔ on=true := by
  have p := marks m
  dsimp only [binary,setup]
  rw [HistoryShape.cost (limit w on) (by unfold start;omega) (List.Subset.refl _)
    (landing _ _) p.2.1 (Ne.symm p.2.2) p.1 (by unfold start;omega)]
  cases on with
  | true => exact iff_of_true (separate p.2.1 (Ne.symm p.2.2)) rfl
  | false =>
    exact ⟨fun ⟨_,t,l⟩ => (Nat.not_le_of_lt ((lower t.1).2 p.1) l).elim,by simp⟩

theorem score (m : Mixed w) (l : 2≤n) : Replay n (plain true) (binary w) := by
  rw [plainEq]
  dsimp only [Shows]
  rw [HistoryArtifact.pair]
  refine ⟨order w,setup w,tip (start w) 3,entries (fun _ => ids),
    lawfulWire (landing _ w),wireSep (limit w true),wireSep (limit w false),
    fun _ p => Nat.le_trans (HistoryJoin.binary _ p) l,HistoryShape.distinct w _ _,rfl,
    visibleTip w _ _,?_⟩
  intro h
  exact Bool.false_ne_true ((signal m false).mp ((h.2.1 _).mp ((signal m true).mpr rfl)))

#print axioms signal
#print axioms score
end HistoryProbe
end Envelope
