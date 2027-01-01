import PairSafe
namespace Envelope
namespace HistoryPairRetry
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

def Handles (C e k : Nat) (t : Nat → Nat → Nat → Tree Nat (Option Bool) Nat) :=
  ∀ (I : Nat → Prop) H B x y c n reply, Bound I H B → UnitRows I H → Ceiling C I H →
    I x → I y → c≠x → Best H [x,y] c n → Recorded H B x y c C reply →
    Retry.Robust reply n (t x y c) e k ∧ Safe C reply (t x y c) e

def attempt (C k x y c : Nat) := Retry.repeatAsk 0 k (strategy C x y c)

theorem adaptive : (∃ t, Handles C e k t) ↔ depth C≤k-e := by
  rw [← HistoryPairRead.law]
  constructor
  · rintro ⟨t,s⟩
    refine ⟨fun x y c => Retry.burn e (t x y c),?_⟩
    intro I H B x y c n f h u b p q z a r
    obtain ⟨v,d⟩ := s _ _ _ _ _ _ _ _ h u b p q z a r
    exact ⟨(Retry.first v).1,(Retry.first v).2,burnSafe d⟩
  rintro ⟨t,s⟩
  refine ⟨fun x y c => Retry.repeatAsk 0 k (t x y c),?_⟩
  intro I H B x y c n f h u b p q z a r
  obtain ⟨v,d,g⟩ := s _ _ _ _ _ _ _ _ h u b p q z a r
  exact ⟨v ▸ Retry.retry 0 _ _ k e d,repeatSafe g⟩

theorem sufficient (l : depth C≤k-e) : Handles C e k (attempt C k) := by
  intro I H B x y c n f h u b p q z a r
  obtain ⟨v,d,g⟩ := achieves C _ _ _ _ _ _ _ _ h u b p q z a r
  exact ⟨v ▸ Retry.retry 0 _ _ k e (Nat.le_trans d l),repeatSafe g⟩

#print axioms adaptive
#print axioms sufficient
end HistoryPairRetry
end Envelope
