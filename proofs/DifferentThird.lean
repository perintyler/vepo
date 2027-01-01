import DifferentAsk
namespace Envelope
namespace HistoryDifferent
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {o : Nat} {f g : Nat → Bool}

def thirds (C o : Nat) : Nat → Nat → Plan
  | 0,l => query C o l (l+1) fun a b => .stop (!a && b)
  | k+1,l =>
    let x := l+3^k
    let y := x+3^k
    query C o x y fun a b =>
      if a then (if b then thirds C o k l else .stop false)
      else (if b then mirror (thirds C o k x) else thirds C o k y)

theorem ternary (p : Reads C o i f) (q : Reads C o j g)
    (u : i<lo+3^k) (v : lo≤j) :
    OK C f g (decide (i=j)) (thirds C o k lo) (k+1) := by
  induction k generalizing f g i j lo with
  | zero =>
    rw [thirds]
    apply askOK p q
    simp only [Nat.pow_zero] at u
    change (!decide (i<lo) && decide (j<lo+1))=decide (i=j)
    apply Bool.eq_iff_iff.mpr
    simp
    omega
  | succ k ih =>
    rw [thirds]
    apply askOK p q
    rw [Nat.pow_succ] at u
    by_cases h : i<lo+3^k <;> by_cases z : j<lo+3^k+3^k <;>
      simp only [h,z,decide_true,decide_false,ite_true,Bool.false_eq_true,ite_false]
    · exact ih p q h v
    · exact (show false=decide (i=j) by simp [show i≠j by omega])
    · rw [show decide (i=j)=decide (j=i) by simp [eq_comm]]
      exact reverseOK (ih q p z (by omega))
    exact ih p q (by omega) (by omega)

#print axioms ternary
end HistoryDifferent
end Envelope
