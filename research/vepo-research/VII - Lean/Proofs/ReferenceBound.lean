import ReferenceBudget
namespace Envelope
namespace HistoryReference
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {P : Hints}

theorem square (m : Nat) : budget m=((m+1)*(m+1))/4 := by
  induction m with
  | zero => decide
  | succ m ih =>
    rw [budget,ih]
    let j := m/2
    rcases (show m=j+j ∨ m=j+j+1 by unfold j;omega) with e|e <;> rw [e] <;>
      simp only [Nat.add_mul,Nat.mul_add,Nat.one_mul,Nat.mul_one] <;> omega

theorem bound (h : Names I B n F r) :
    (certificate F P n).length≤(n-1)*(n-1)/4+1 := by
  by_cases v : n<2
  · simp [certificate,show n-2=0 by omega,collect]
  have a := cost (P:=P) (m:=n-2) (i:=0) h (by omega)
  rw [square,show n-2+1=n-1 by omega] at a
  unfold certificate
  omega

#print axioms square
#print axioms bound
end HistoryReference
end Envelope
