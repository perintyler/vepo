import ClosedRows
namespace Envelope
namespace HistoryClosed
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {A F' : Nat → Nat → Prop}

theorem reduce (l : 3≤d) (r : Sweep d B I H G) : Bits B I H G := by
  intro x y p q _
  have a : 1≤HistoryPairRead.length x y 1 ∧ HistoryPairRead.length x y 1≤d := by
    unfold HistoryPairRead.length HistoryPairRead.offset;split <;> omega
  exact r _ _ p q _ a.1 a.2 _

theorem fullKey (h : Rewire.Box I A B) (g : Rewire.Box I F' B)
    (s : DAG A) (t : DAG F') (a : Closed I A) (b : Closed I F') :
    Substitutable I (row I A) (row I F') ↔ Bits B I (row I A) (row I F') := by
  constructor
  · intro m
    apply HistoryClosed.reduce (d:=3) (by decide)
    apply bitsOf (Rewire.cut h) (Rewire.cut g) (Rewire.units ..) (Rewire.units ..)
    exact fun E l z w F _ o => m E l z w _ o
  intro r
  rw [(rows h g s t a b).mp r]
  exact fun _ _ _ _ _ _ => ⟨rfl,fun _ => Iff.rfl,fun _ => Iff.rfl⟩

theorem lift (h : Rewire.Box I A B) (g : Rewire.Box I F' B)
    (s : DAG A) (t : DAG F') (a : Closed I A) (b : Closed I F') :
    Seen I (row I A) (row I F') [0,1] ↔ Substitutable I (row I A) (row I F') := by
  refine ⟨fun m => ?_,fun m E l z w F _ o => m E l z w _ o⟩
  apply (fullKey h g s t a b).mpr
  exact HistoryClosed.reduce (d:=3) (by decide)
    (bitsOf (Rewire.cut h) (Rewire.cut g) (Rewire.units ..) (Rewire.units ..) m)

#print axioms reduce
#print axioms fullKey
#print axioms lift
end HistoryClosed
end Envelope
