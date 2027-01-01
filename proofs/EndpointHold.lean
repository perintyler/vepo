import LossesLaw
namespace Envelope
namespace HistoryEndpoint
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def hold (L : Nat) : Nat → Bool → Bool → Dual
  | 0,v,w => .stop (decide (v=w))
  | k+1,v,w => .ask L fun b => hold L k (b.1.getD v) (b.2.getD w)

theorem stored {f g : Nat → Bool} {v w : Bool} (s : 1≤i ∧ i≤2*C+1)
    (l : e<k ∨ v=f i) (r : d<k ∨ w=g i) :
    Good C f g (decide (f i=g i)) (hold i k v w) e d k := by
  induction k generalizing v w e d with
  | zero =>
    have a := l.resolve_left (by omega)
    have b := r.resolve_left (by omega)
    subst v w
    rfl
  | succ k ih =>
    refine ⟨s,ih (.inr rfl) (.inr rfl),?_,?_,?_⟩
    · intro h
      exact ih (l.imp_left (by omega)) (.inr rfl)
    · intro h
      exact ih (.inr rfl) (r.imp_left (by omega))
    intro h u
    exact ih (l.imp_left (by omega)) (r.imp_left (by omega))

def Tests (C e d k : Nat) (s : Nat → Nat → Dual) :=
  ∀ (I : Nat → Prop) B x y H G n m f g,
    Known C I B x y y H n f → Known C I B x y y G m g →
    Good C f g (decide (n=m)) (s x y) e d k

#print axioms stored
end HistoryEndpoint
end Envelope
