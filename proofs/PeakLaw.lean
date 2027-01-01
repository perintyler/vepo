import PeakCost
namespace Envelope
namespace HistoryPeak
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def limit (n : Nat) := if n<4 then n-2 else (n-1)*(n-1)/4+1

theorem small (F : Nat → Nat) (P : Hints) (l : n<4) :
    (HistoryReference.certificate F P n).length=n-2 := by
  by_cases b : n≤2
  · simp [HistoryReference.certificate,show n-2=0 by omega,collect]
  have : n=3 := by omega
  subst n
  simp [HistoryReference.certificate,collect,source]
  cases P (F 0) <;> simp [negative]

theorem law (h : Names I B n F r) :
    (∀ P, (HistoryReference.certificate F P n).length≤limit n) ∧
    ∃ A P, Line I B r A ∧ Sparse I r A ∧ Describes I r A P ∧
      (HistoryReference.certificate F P n).length=limit n := by
  obtain ⟨l,s,o⟩ := peakOK h
  refine ⟨fun P => ?_,peak I r n,hint F r n,l,s,o,?_⟩
  · unfold limit
    split
    · next a => exact Nat.le_of_eq (HistoryPeak.small _ _ a)
    exact HistoryReference.bound h
  unfold limit
  split
  · next a => exact HistoryPeak.small _ _ a
  exact attain h (by omega)

#print axioms small
#print axioms law
end HistoryPeak
end Envelope
