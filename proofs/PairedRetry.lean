import PairedDiagonal
namespace Envelope
namespace HistoryPaired
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

abbrev RetryTest := Tree Nat (Option (Bool × Bool)) Bool

def Safe (C : Nat) (f : Nat → Bool × Bool) : RetryTest → Nat → Prop
  | .stop _,_ => True
  | .ask L step,e => (1≤L ∧ L≤2*C+1) ∧ HistoryPaired.Safe C f (step (some (f L))) e ∧
      (0<e → HistoryPaired.Safe C f (step none) (e-1))

theorem legal {s : Test} {f : Nat → Bool × Bool}
    (p : ∀ L∈trace f s, 1≤L ∧ L≤2*C+1) :
    HistoryPaired.Safe C f (Retry.repeatAsk false k s) e := by
  induction k generalizing s e with
  | zero => cases s <;> trivial
  | succ k ih =>
    cases s with
    | stop => trivial
    | ask L step =>
      exact ⟨p L (by simp [trace]),ih (fun _ m => p _ (List.mem_cons_of_mem L m)),
        fun _ => ih p⟩

def Tests (C e k : Nat) (t : Nat → Nat → Nat → RetryTest) :=
  ∀ (I : Nat → Prop) B x y c H G n m f g,
    Known C I B x y c H n f → Known C I B x y c G m g →
    Retry.Robust (both f g) (decide (n=m)) (t x y c) e k ∧
      HistoryPaired.Safe C (both f g) (t x y c) e

def ask (C k x y c : Nat) := Retry.repeatAsk false k (HistoryPaired.check C x y c)

theorem sufficient (l : depth C≤k-e) : HistoryPaired.Tests C e k (ask C k) := by
  intro I B x y c H G n m f g a b
  obtain ⟨v,r,s⟩ := HistoryPaired.run a b
  exact ⟨v ▸ Retry.retry false _ _ k e (Nat.le_trans r l),HistoryPaired.legal s⟩

#print axioms legal
#print axioms sufficient
end HistoryPaired
end Envelope
