import LossesSides
namespace Envelope
namespace HistoryLosses
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {f g h : Nat → Bool} {R : Dual}

theorem three (a : ∀ L, f L=g L ∨ f L=h L)
    (p : Good C f f true R e d k) (q : Good C g f false R e d k)
    (r : Good C f h false R e d k) : e+d+2≤k := by
  induction R generalizing e d k with
  | stop v =>
    have a : v=true := p
    have b : v=false := q
    simp [a] at b
  | ask L step ih =>
    cases k with
    | zero => exact (show False from p).elim
    | succ k =>
      rcases a L with b|b
      · have y := q.2.1
        rw [← b] at y
        by_cases z : 0<d
        · have u := q.2.2.2.1 z
          rw [← b] at u
          have := ih _ (p.2.2.2.1 z) u (r.2.2.2.1 z)
          omega
        have := HistoryLosses.left p.2.1 y
        omega
      have y := r.2.1
      rw [← b] at y
      by_cases z : 0<e
      · have u := r.2.2.1 z
        rw [← b] at u
        have := ih _ (p.2.2.1 z) (q.2.2.1 z) u
        omega
      have := HistoryLosses.right p.2.1 y
      omega

#print axioms three
end HistoryLosses
end Envelope
