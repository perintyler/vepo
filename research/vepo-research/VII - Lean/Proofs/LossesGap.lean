import LossesThree
namespace Envelope
namespace HistoryLosses
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {R : Dual}

def All (C : Nat) (w : Word) (R : Dual) (e d k : Nat) :=
  ∀ i∈w, ∀ j∈w, Good C (bit i) (bit j) (decide (i=j)) R e d k

theorem triple (a : i<j) (b : j<t) (p : All C w R e d k)
    (u : i∈w) (v : j∈w) (z : t∈w) : e+d+2≤k := by
  have x := p j v j v
  have y := p i u j v
  have f := p j v t z
  simp only [decide_true,show i≠j by omega,
    show j≠t by omega,decide_false] at x y f
  apply three _ x y f
  intro L
  by_cases h : j<L-1
  · left; simp [bit,h,show i<L-1 by omega]
  right; simp [bit,h,show ¬t<L-1 by omega]

theorem base (s : w.Pairwise (· < ·)) (p : All C w R e d k) (l : k≤e+d+1) :
    w.length≤2 := by
  match w with
  | [] | [_] | [_,_] => simp
  | i::j::t::v =>
    have a := List.pairwise_cons.mp s
    have b := List.pairwise_cons.mp a.2
    have := triple (i:=i) (j:=j) (t:=t) (a.1 j (by simp)) (b.1 t (by simp))
      p (by simp) (by simp) (by simp)
    omega

#print axioms triple
#print axioms base
end HistoryLosses
end Envelope
