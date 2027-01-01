import ManyHidden
namespace Envelope
namespace HistoryMany
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

theorem unlimited : Unlimited d k 1 Q P ↔ Condition d k Q P :=
  ⟨HistoryMany.necessary,fun t => freeOf (HistoryPadding.law.mpr t)⟩

theorem law (l : 1≤m) : Transfer d k m 1 Q P ↔ Condition d k Q P :=
  ⟨fun t => HistoryMany.necessary (freeOf t),fun t => HistoryMany.positive l (HistoryPadding.law.mpr t)⟩

theorem collapse (l : 1≤m) : Transfer d k m 1 Q P ↔ Unlimited d k 1 Q P :=
  (HistoryMany.law l).trans unlimited.symm

theorem check (l : 1≤m) :
    HistoryUnarySolve.check d k T S=true ↔ Transfer d k m 1 (listed T) (listed S) := by
  rw [HistoryUnarySolve.law,HistoryMany.law l,HistoryPadding.law]

theorem compact :
    HistoryUnarySolve.compact d k T S=true ↔ Unlimited d k 1 (listed T) (listed S) :=
  HistoryUnarySolve.compactLaw.trans (collapse (Nat.le_refl _))

theorem least (l : 1≤m) (p : HistoryUnarySolve.minimum k T S=some a) :
    Transfer d k m 1 (listed T) (listed S) ↔ a≤d := by
  rw [HistoryMany.law l,← HistoryPadding.law,HistoryUnarySolve.least p]

theorem impossible : HistoryUnarySolve.minimum k T S=none ↔
    ¬∃ d, Unlimited d k 1 (listed T) (listed S) := by
  simp only [HistoryUnarySolve.impossible,unlimited,HistoryPadding.law]

theorem pair (a : 2≤k) (l : 1≤m) :
    Transfer d k m 1 HistoryAcyclic.skew HistoryAcyclic.pairTest ↔ 2≤d := by
  rw [HistoryMany.law l,← HistoryPadding.law,HistoryAcyclic.rows a]

#print axioms unlimited
#print axioms law
#print axioms collapse
#print axioms check
#print axioms compact
#print axioms least
#print axioms impossible
#print axioms pair
end HistoryMany
end Envelope
