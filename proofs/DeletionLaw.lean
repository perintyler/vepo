import DeletionDirect
namespace Envelope
namespace HistoryDeletion
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

theorem necessary (t : Cuts k m n Q P) : HistoryJoin.Tests k m n Q P := by
  rw [HistoryDirect.law,Criterion]
  split
  · next h =>
      subst m
      split
      · exact direct t
      split
      · exact projections t (by omega)
      exact small t (by omega) (by omega)
  split
  · exact raw t
  split
  · exact small t (by omega) (by omega)
  exact images t (by omega)

theorem cuts : Cuts k m n Q P ↔ HistoryJoin.Tests k m n Q P :=
  ⟨necessary,fun t => cutsOf (graphsOf t)⟩

theorem graphs : Graphs k m n Q P ↔ HistoryJoin.Tests k m n Q P :=
  ⟨fun t => necessary (cutsOf t),graphsOf⟩

theorem law : Cuts k m n Q P ↔ Graphs k m n Q P :=
  cuts.trans graphs.symm

theorem decideCuts : HistoryBudget.check k m n T S=true ↔ Cuts k m n (listed T) (listed S) :=
  HistoryBudget.law.trans cuts.symm

theorem threshold (h : HistoryBudget.cutoff m n T S=some x) (k : Nat) :
    Cuts k m n (listed T) (listed S) ↔ k<x :=
  cuts.trans (HistoryBudget.threshold h k)

theorem allCaps : HistoryBudget.cutoff m n T S=none ↔
    ∀ k, Cuts k m n (listed T) (listed S) := by
  simp only [HistoryBudget.allCaps,cuts]

#print axioms necessary
#print axioms cuts
#print axioms graphs
#print axioms law
#print axioms decideCuts
#print axioms threshold
#print axioms allCaps
end HistoryDeletion
end Envelope
