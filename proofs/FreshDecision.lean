import FreshOld
namespace Envelope
namespace HistoryFreshSolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def check (d k m n : Nat) (T S : List Word) :=
  if 2≤n then decide (k<2) || !HistoryOld.active S
  else if m=0 then testZero d k n T S
  else if n=0 then isolated d k T S
  else HistoryUnarySolve.compact d k T S

theorem law :
    check d k m n T S=true ↔ Transfer d k m n (listed T) (listed S) := by
  unfold check
  split
  · next l =>
    rw [HistoryDeep.law l]
    simp only [Bool.or_eq_true,decide_eq_true_eq,Bool.not_eq_true',HistoryDirect.Small]
    apply or_congr_right
    rw [← Bool.not_eq_true,HistoryOld.activeLaw]
    simp [Active]
  next l =>
    split
    · next e => subst m;exact HistoryHorizon.decision
    next a =>
      split
      · next z => subst n;exact old (by omega)
      next z =>
        have e : n=1 := by omega
        subst n
        exact HistoryMany.compact.trans (HistoryMany.collapse (by omega)).symm

#print axioms law
end HistoryFreshSolve
end Envelope
