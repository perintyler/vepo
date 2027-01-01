import PairExact
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

def minimum (C k m n : Nat) : Option Nat :=
  if k<2 ∨ n<2 ∨ C<2 then some 0
  else if 2≤m then some (2*C+1)
  else none

theorem decision : Capped C d k m n HistoryAcyclic.pairTest HistoryAcyclic.pairTest ↔
    ∃ i, minimum C k m n=some i ∧ i≤d := by
  rw [HistoryPairProbe.law]
  unfold minimum
  split
  · simp;omega
  split <;> simp <;> omega

theorem examples :
    minimum 3 2 1 2=none ∧ minimum 3 2 2 2=some 7 ∧
    minimum 1 2 1 2=some 0 ∧ minimum 3 2 0 1=some 0 := by
  decide +kernel

#print axioms decision
#print axioms examples
end HistoryPairProbe
end Envelope
