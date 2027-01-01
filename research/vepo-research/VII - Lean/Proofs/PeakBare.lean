import PeakModel
namespace Envelope
namespace HistoryPeak
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem pairCost (F : Nat → Nat) (x i m : Nat) :
    (negative F x none i m).length=(m+1)/2 := by
  induction i,m using negative.induct F x none with
  | case1 => simp [negative]
  | case2 => simp [negative]
  | case3 _ _ e _ => cases e
  | case4 i m _ ih =>
    simp [negative,ih]
    omega

theorem bareCost (b : n=i+m+2) :
    (collect F (fun _ => none) n i m).length=HistoryReference.budget m := by
  induction m generalizing i with
  | zero => rfl
  | succ m ih =>
    rw [collect,List.length_append,ih (by omega),HistoryReference.budget]
    simp only [source,pairCost]
    omega

theorem plain (F : Nat → Nat) (n : Nat) :
    (HistoryReference.certificate F (fun _ => none) n).length=(n-1)*(n-1)/4 := by
  by_cases l : n<2
  · simp [HistoryReference.certificate,show n-2=0 by omega,collect,show n-1=0 by omega]
  unfold HistoryReference.certificate
  rw [bareCost (by omega),HistoryReference.square,show n-2+1=n-1 by omega]

#print axioms pairCost
#print axioms bareCost
#print axioms plain
end HistoryPeak
end Envelope
