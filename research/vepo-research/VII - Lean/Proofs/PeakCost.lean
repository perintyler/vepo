import PeakBare
namespace Envelope
namespace HistoryPeak
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem cost (h : Names I B n F r) (b : n=i+m+2) (a : 2≤m) :
    (collect F (hint F r n) n i m).length=HistoryReference.budget m+1 := by
  induction m generalizing i with
  | zero => omega
  | succ m ih =>
    have u : hint F r n (F i)=none := by
      simp [hint,(h.1 i (by omega)).2,show i+3≠n by omega]
    by_cases t : m=1
    · subst m
      have v : hint F r n (F (i+1))=some (F (i+2+1)) := by
        simp [hint,(h.1 (i+1) (by omega)).2,show i+1+3=n by omega,show n-1=i+2+1 by omega]
      simp [collect,source,u,v,show n-(i+2)=2 by omega,negative,HistoryReference.budget]
    have v : hint F r n (F (i+1))=none := by
      simp [hint,(h.1 (i+1) (by omega)).2,show i+1+3≠n by omega]
    rw [collect,List.length_append,ih (by omega) (by omega),HistoryReference.budget]
    simp only [source,u,v,pairCost]
    omega

theorem attain (h : Names I B n F r) (b : 4≤n) :
    (HistoryReference.certificate F (hint F r n) n).length=(n-1)*(n-1)/4+1 := by
  unfold HistoryReference.certificate
  rw [HistoryPeak.cost h (by omega) (by omega),HistoryReference.square,show n-2+1=n-1 by omega]

#print axioms cost
#print axioms attain
end HistoryPeak
end Envelope
