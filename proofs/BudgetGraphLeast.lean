import BudgetGraphMin
namespace Envelope
namespace HistoryBudgetGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph
variable {on detour : Bool}

theorem least (p : minimum k n T S=some a) :
    Transfer d k 0 n (listed T) (listed S) ↔ a≤d := by
  rw [← zeroCuts,← isolated,p]
  simp

theorem allCaps :
    (∀ k, ∃ d, Cuts d k m n (listed T) (listed S)) ↔
      ∃ d, ∀ k, Transfer d k m n (listed T) (listed S) :=
  ⟨fun t => ⟨budget T,fun k => normal.mp (t k)⟩,
    fun ⟨d,t⟩ k => ⟨d,cutsOf (graphsOf (t k))⟩⟩

theorem examples :
    minimum 3 0 [[1,2,3,4],[1,2,3]] [[1,2,3]]=some 1 ∧
    minimum 3 0 [[1,2,3],[1,2]] [[1,2,3]]=some 0 ∧
    minimum 3 0 [[1,2]] [[1,2,3]]=none ∧
    cutoff 2 2 [[1,2]] [[1,2]]=some 2 ∧
    cutoff 1 1 [[1,2]] [[1,2]]=none := by
  decide +kernel

#print axioms least
#print axioms allCaps
#print axioms examples
end HistoryBudgetGraph
end Envelope
