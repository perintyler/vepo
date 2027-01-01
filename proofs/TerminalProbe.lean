import PeakLaw
namespace Envelope
namespace HistoryTerminal
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Sink (A : Nat → Nat → Prop) (y : Nat) := ∀ z, ¬A y z
def Fast (A : Nat → Nat → Prop) (x y k : Nat) := ∃ i, Route A x y i ∧ i≤k

theorem probe (h : Box I A B) (p : I x) (q : I y) (u : x≠y) (s : Sink A y) :
    Probe (row I A) B x y y (HistoryPairRead.length x y k) ↔ Fast A x y k := by
  rw [HistoryUnknown.off (Rewire.cut h) (Rewire.units ..) p q u.symm
    (by unfold HistoryPairRead.length;omega)]
  constructor
  · rintro ⟨n,b,t⟩
    obtain ⟨i,j,v,_,l⟩ := HistoryPairCost.split b.1
    unfold HistoryPairRead.length at t
    exact ⟨i,v.2,by omega⟩
  rintro ⟨i,a,t⟩
  obtain ⟨v,w⟩ := Copies.shortest (H:=row I A) (x:=x) (c:=y) ⟨_,p,a⟩
  refine ⟨_,⟨pairSum v ((Rewire.units ..).refl _ q),?_⟩,?_⟩
  · intro z m f
    obtain ⟨b,c,e,⟨_,r⟩,l⟩ := HistoryPairCost.split f
    cases r with
    | self => have := w _ e;unfold Before;omega
    | step e _ => exact False.elim (s _ e)
  · have := w i ⟨p,a⟩
    unfold HistoryPairRead.length
    omega

#print axioms probe
end HistoryTerminal
end Envelope
