import OldPadNeed
namespace Envelope
namespace HistoryOldPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistoryMany HistoryLine
variable {F f : Nat → Nat} {A C D : Word}

theorem sufficient (c : HistoryOldPadding.Criterion d k Q P) : Transfer d k 1 0 Q P := by
  intro I H G B a h g r s t w p
  by_cases j : k<2
  · exact trivialCap (m:=0) (Q:=fun _ => False) (P:=P) j _ _ _ _ a h g r s
      (fun _ t => t.elim) _ p
  by_cases z : Mixed w
  · obtain ⟨v,q,b,l⟩ := c.1 (by omega) ⟨w,p,z⟩
    have e := HistoryHorizon.detect h g b l (t _ q)
    by_cases f : width w≤k
    · obtain ⟨u,y,a⟩ := c.2 _ p z f
      exact HistoryOldPadding.target h g r s e z a (t _ y)
    exact (HistoryZero.wide h g a (by omega) z).mpr e
  exact (HistoryZero.alone h g z).mpr (units r s)

theorem unrestricted : Unlimited d k 0 Q P ↔ HistoryOldPadding.Criterion d k Q P :=
  ⟨HistoryOldPadding.necessary,fun c => freeOf (HistoryOldPadding.sufficient c)⟩

theorem law (l : 1≤m) : Transfer d k m 0 Q P ↔ HistoryOldPadding.Criterion d k Q P :=
  ⟨fun t => HistoryOldPadding.necessary (freeOf t),
    fun c => HistoryMany.positive l (HistoryOldPadding.sufficient c)⟩

theorem collapse (l : 1≤m) (e : n≤1) :
    Transfer d k m n Q P ↔ Unlimited d k n Q P := by
  rcases (show n=0 ∨ n=1 by omega) with rfl|rfl
  · exact (HistoryOldPadding.law l).trans unrestricted.symm
  exact HistoryMany.collapse l

theorem pair (a : 2≤k) (l : 1≤m) (e : n≤1) :
    Transfer d k m n HistoryAcyclic.skew HistoryAcyclic.pairTest ↔ 2≤d :=
  (HistoryOldPadding.collapse l e).trans
    ((HistoryOldPadding.collapse (Nat.le_refl _) e).symm.trans (HistoryAcyclic.rowLaw a e))

#print axioms sufficient
#print axioms unrestricted
#print axioms law
#print axioms collapse
#print axioms pair
end HistoryOldPadding
end Envelope
