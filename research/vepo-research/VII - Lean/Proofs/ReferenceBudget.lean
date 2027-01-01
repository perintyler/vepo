import ReferenceValid
namespace Envelope
namespace HistoryReference
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {P : Hints}

def mark : Option Nat → Nat
  | none => 0
  | some _ => 1

def budget : Nat → Nat
  | 0 => 0
  | m+1 => (m+2)/2+budget m

theorem cost (h : Names I B n F r) (b : n=i+m+2) :
    (collect F P n i m).length+mark (P (F i))≤budget m+1 := by
  induction m generalizing i with
  | zero =>
    simp only [collect,budget,List.length_nil]
    cases P (F i) <;> simp [mark]
  | succ m ih =>
    rw [collect,List.length_append,budget]
    have k := ih (i:=i+1) (by omega)
    unfold source
    cases e : P (F i) with
    | none =>
      have a := lengthBound (x:=F i) (stop:=P (F (i+1))) (i:=i+2)
        (m:=n-(i+2)) h (by omega)
      have l : skip r (P (F (i+1))) (i+2)≤mark (P (F (i+1))) := by
        cases P (F (i+1)) <;> simp [skip,mark] <;> split <;> omega
      simp only [mark]
      omega
    | some y =>
      simp only [mark,List.length_cons,List.length_nil]
      by_cases z : m=0
      · subst m;simp [collect,budget]
      by_cases z' : m=1
      · subst m
        have w : n-(i+1+2)=1 := by omega
        simp only [collect,source,w,budget,List.length_append,List.length_nil]
        cases P (F (i+1)) <;> simp [negative]
      omega

#print axioms cost
end HistoryReference
end Envelope
