import LongBinary
namespace Envelope
namespace HistoryLong
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

theorem existence :
    (∃ d, Transfer d k m n (listed T) P) ↔ Transfer (budget T) k m n (listed T) P := by
  refine ⟨?_,fun t => ⟨_,t⟩⟩
  rintro ⟨d,t⟩
  by_cases b : n≤1
  · exact (HistoryHorizon.finite b).mpr (ordinary t)
  exact (HistoryLong.finite (by omega)).mpr ((HistoryLong.finite (by omega)).mp t)

def enough (k m n : Nat) (T S : List Word) :=
  if n≤1 then HistoryBudget.check k m n T S else HistoryBudget.passes k (HistoryBudget.small S)

theorem decision :
    enough k m n T S=true ↔ ∃ d, Transfer d k m n (listed T) (listed S) := by
  rw [existence,enough]
  split
  · next a => rw [HistoryBudget.law,HistoryHorizon.finite a]
  rw [HistoryBudget.smallLaw,HistoryLong.finite (by omega)]

theorem gap (d : Nat) :
    Tests 2 2 2 (listed [[0,1]]) (listed [[0,1]]) ∧
    ¬Transfer d 2 2 2 (listed [[0,1]]) (listed [[0,1]]) := by
  refine ⟨fun _ _ _ _ _ _ _ _ _ q => q,?_⟩
  rw [HistoryLong.finite (by decide),← HistoryBudget.smallLaw]
  decide +kernel

#print axioms existence
#print axioms decision
#print axioms gap
end HistoryLong
end Envelope
