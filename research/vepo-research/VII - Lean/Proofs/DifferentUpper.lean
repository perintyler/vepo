import DifferentThird
namespace Envelope
namespace HistoryDifferent
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {o : Nat} {f g : Nat → Bool}

def halves (C o : Nat) : Nat → Nat → Plan
  | 0,_ => .stop true
  | k+1,l =>
    let x := l+2^k
    query C o x x fun a b =>
      if a=b then (if a then halves C o k l else halves C o k x) else .stop false

theorem binary (p : Reads C o i f) (q : Reads C o j g)
    (u : lo≤i) (v : lo≤j) (a : i<lo+2^k) (b : j<lo+2^k) :
    OK C f g (decide (i=j)) (halves C o k lo) k := by
  induction k generalizing lo with
  | zero =>
    simp only [Nat.pow_zero] at a b
    exact (show true=decide (i=j) by simp [show i=j by omega])
  | succ k ih =>
    rw [halves]
    apply askOK p q
    rw [Nat.pow_succ] at a b
    by_cases h : i<lo+2^k <;> by_cases z : j<lo+2^k <;> simp [h,z]
    · exact ih u v h z
    · exact (show false=decide (i=j) by simp [show i≠j by omega])
    · exact (show false=decide (i=j) by simp [show i≠j by omega])
    exact ih (by omega) (by omega) (by omega) (by omega)

def choose (C o k lo n : Nat) : Plan :=
  if n≤2^k then halves C o k lo else thirds C o (k-1) lo

theorem solves (p : Reads C o i f) (q : Reads C o j g)
    (u : lo≤i) (v : lo≤j) (a : i<lo+n) (b : j<lo+n) (r : n≤limit k) :
    OK C f g (decide (i=j)) (HistoryDifferent.choose C o k lo n) k := by
  unfold HistoryDifferent.choose
  split
  · exact binary p q u v (by omega) (by omega)
  unfold limit at r
  cases k with
  | zero => simp only [wide] at r;omega
  | succ k =>
    simp only [wide] at r
    exact ternary (k:=k) p q (by omega) v

#print axioms binary
#print axioms solves
end HistoryDifferent
end Envelope
