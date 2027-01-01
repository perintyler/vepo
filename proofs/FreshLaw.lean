import FreshLimits
namespace Envelope
namespace HistoryFreshSolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def Required (d k m n : Nat) (Q P : Policy) : Prop :=
  if 2≤n then HistoryDirect.Small k P
  else if m=0 then Tests k 0 n Q P ∧ Trigger d k Q P
  else if n=0 then HistoryOldPadding.Criterion d k Q P
  else HistoryMutual.Condition d k Q P

theorem complete : Transfer d k m n Q P ↔ Required d k m n Q P := by
  unfold Required
  split
  · next l => exact HistoryDeep.law l
  next b =>
    split
    · next h => subst m;exact HistoryHorizon.zero
    next a =>
      split
      · next e => subst n;exact HistoryOldPadding.law (by omega)
      next e => rw [show n=1 by omega];exact HistoryMany.law (by omega)

theorem allSources :
    check d k 1 n T S=true ↔ HistoryMany.Unlimited d k n (listed T) (listed S) :=
  HistoryFreshSolve.law.trans (collapse (Nat.le_refl _))

theorem contrast :
    minimum 2 0 0 [[0,0,1]] [[0,1]]=none ∧
    minimum 2 1 0 [[0,0,1]] [[0,1]]=some 2 ∧
    minimum 3 1 0 [[0,1,2]] [[0,1,2]]=some 1 ∧
    minimum 3 1 1 [[0,1,2]] [[0,1,2]]=some 2 ∧
    minimum 3 2 2 [[0,1,2]] [[0,1,2]]=none := by
  decide +kernel

#print axioms complete
#print axioms allSources
#print axioms contrast
end HistoryFreshSolve
end Envelope
