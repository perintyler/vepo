import BridgeScore
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

theorem visible (p : Mark w a b) (on : Bool) (u : i∈w) (v : j∈w) :
    Reach (history w a b on) i j ↔ i=j ∨ (i=a ∧ j=b) := by
  have h := raiseBound (bound p on) (show CoverDAG.cap w≤ceiling w from Nat.le_add_right _ _)
  rw [← Duel.reach h (cut (finite p on)) (equiv p on) i j u v]
  constructor
  · rintro ⟨_,r⟩
    rcases r.1 with q|q
    · exact .inl (selfOnly v q).symm
    exact .inr ⟨q.1,q.2.1⟩
  rintro (rfl|⟨rfl,rfl⟩)
  · exact ⟨_,(units ..).refl i u⟩
  exact ⟨_,(fork p).mpr (.inr ⟨rfl,rfl,rfl⟩)⟩

theorem reach (p : Mark w a b) :
    Leaves.ReachEq (members w) (history w a b true) (history w a b false) := by
  intro i j u v
  rw [visible p true u v,visible p false u v]

theorem fewer (p : Mark w a b) :
    ¬w⊆maxima (history w a b on) v := by
  classical
  intro q
  obtain ⟨t,_⟩ := List.mem_filter.mp (q p.1)
  obtain ⟨_,h⟩ := List.mem_filter.mp (q p.2.1)
  exact of_decide_eq_true h a (List.mem_eraseDups.mp t) p.2.2
    ((visible p on p.1 p.2.1).mpr (.inr ⟨rfl,rfl⟩))

#print axioms visible
#print axioms reach
#print axioms fewer
end HistoryBridge
end Envelope
