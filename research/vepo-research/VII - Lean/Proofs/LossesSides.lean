import LossesCore
namespace Envelope
namespace HistoryLosses
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {f g h : Nat → Bool} {R : Dual}

theorem left (p : Good C f g true R e d k) (q : Good C h g false R e d k) : e<k := by
  induction R generalizing e d k with
  | stop v =>
    have a : v=true := p
    have b : v=false := q
    simp [a] at b
  | ask L step ih =>
    cases k with
    | zero => exact (show False from p).elim
    | succ k =>
      by_cases a : 0<e
      · have := ih _ (p.2.2.1 a) (q.2.2.1 a)
        omega
      omega

theorem right (p : Good C f g true R e d k) (q : Good C f h false R e d k) : d<k := by
  induction R generalizing e d k with
  | stop v =>
    have a : v=true := p
    have b : v=false := q
    simp [a] at b
  | ask L step ih =>
    cases k with
    | zero => exact (show False from p).elim
    | succ k =>
      by_cases a : 0<d
      · have := ih _ (p.2.2.2.1 a) (q.2.2.2.1 a)
        omega
      omega

#print axioms left
#print axioms right
end HistoryLosses
end Envelope
