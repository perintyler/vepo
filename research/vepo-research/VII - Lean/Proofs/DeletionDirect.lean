import DeletionOrdinary
namespace Envelope
namespace HistoryDeletion
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

theorem fromBridge (t : Cuts k 0 n Q P) (p : Mark w a b) (l : width w≤k) (z : ¬Supplied Q w) :
    ∀ u, P u → AtMost n (members w) (HistoryBridge.history w a b true)
      (HistoryBridge.history w a b false) u :=
  t _ _ _ _ _ _ (HistoryInterface.capLaw.mpr l) (HistoryBridge.finite p true)
    (HistoryBridge.finite p false) (HistoryBridge.dag p true) (HistoryBridge.dag p false)
    (HistoryBridge.edge p) ((HistoryBridge.detect p).mpr z)

theorem direct (t : Cuts k 0 n Q P) : HistoryDirect.Check k Q P := by
  refine ⟨needed t,?_⟩
  rintro w q ⟨a,x,b,y,d⟩ l
  have p : Mark w a b := ⟨x,y,d⟩
  exact Classical.byContradiction fun z => HistoryBridge.identity p n (fromBridge t p l z _ q)

theorem projections (t : Cuts k 0 n Q P) (l : 1≤n) :
    HistoryDirect.Images k Q P := by
  intro w q
  obtain ⟨a,x,b,y,d⟩ := q.1
  have p : Mark w a b := ⟨x,y,d⟩
  exact Classical.byContradiction fun z => HistoryBridge.projected p l q (fromBridge t p q.2.1 z)

#print axioms fromBridge
#print axioms direct
#print axioms projections
end HistoryDeletion
end Envelope
