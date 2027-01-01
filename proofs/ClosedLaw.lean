import ClosedShort
namespace Envelope
namespace HistoryClosed
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Complete (d : Nat) :=
  ∀ (I : Nat → Prop) (A F : Nat → Nat → Prop) B,
    Rewire.Box I A B → Rewire.Box I F B → DAG A → DAG F → Closed I A → Closed I F →
    (Substitutable I (row I A) (row I F) ↔ Sweep d B I (row I A) (row I F))

theorem law : HistoryClosed.Complete d ↔ 3≤d := by
  constructor
  · intro m
    have v := valid (on:=true)
    have w := valid (on:=false)
    apply Classical.byContradiction
    intro z
    have h := (m _ _ _ _ v.1 w.1 v.2.1 w.2.1 v.2.2 w.2.2).mpr (hidden (by omega))
    exact different ((fullKey v.1 w.1 v.2.1 w.2.1 v.2.2 w.2.2).mp h)
  intro l I A F B h g s t a b
  constructor
  · intro m
    exact bitsOf (Rewire.cut h) (Rewire.cut g) (Rewire.units ..) (Rewire.units ..)
      ((HistoryClosed.lift h g s t a b).mpr m)
  exact fun w => (fullKey h g s t a b).mpr (HistoryClosed.reduce l w)

theorem examples : ¬HistoryClosed.Complete 2 ∧ HistoryClosed.Complete 3 := by
  rw [law,law];decide +kernel

#print axioms law
#print axioms examples
end HistoryClosed
end Envelope
