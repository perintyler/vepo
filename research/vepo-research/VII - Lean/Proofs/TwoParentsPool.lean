import TwoParentsCore
namespace Envelope
namespace HistoryTwoParents
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem rankEq (h : Names I B n F r) (p : I x) (q : I y) (e : r x=r y) : x=y :=
  (h.2 _ p).2.1.symm.trans ((congrArg F e).trans (h.2 _ q).2.1)

theorem pool (l : Line I B r A) (s : Sparse I r A)
    (p : I x) (q : I y) (u : I z) (a : r x+1<r z) (b : r z+1=r y)
    (no : ∀ v, A x v → A v y → v=z) :
    Probe (row I A) B x y y (HistoryPairRead.length x y 2) ↔ A x z ∨ A x y := by
  have e : x≠y := by rintro rfl;omega
  rw [off (Rewire.cut l.1) (Rewire.units ..) p q e.symm (by unfold HistoryPairRead.length;omega)]
  constructor
  · rintro ⟨m,d,w⟩
    obtain ⟨i,j,o,g,v⟩ := HistoryPairCost.split d.1
    have t := l.2.1 _ _ g.2
    unfold HistoryPairRead.length at w
    have t' : i≠0 := fun a => e ((Rewire.units ..).zero _ _ (a ▸ o))
    rcases (show i=1 ∨ i=2 by omega) with rfl|rfl
    · cases o.2 with
      | step f z => cases z;exact .inr f
    cases o.2 with
    | step f t =>
      cases t with
      | step g j =>
        cases j
        exact .inl ((no _ f g) ▸ f)
  rintro (v|v)
  · exact ⟨2,tight l s p q u a b v,Nat.le_refl _⟩
  exact ⟨1,(HistoryClosed.edge l.2.1 p q e).mp v,by unfold HistoryPairRead.length;omega⟩

#print axioms rankEq
#print axioms pool
end HistoryTwoParents
end Envelope
