import PairReadLaw
namespace Envelope
namespace HistoryPairRetry
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

def Safe (C : Nat) (f : Nat → Bool) : Tree Nat (Option Bool) Nat → Nat → Prop
  | .stop _,_ => True
  | .ask L step,e => (1≤L ∧ L≤2*C+1) ∧ Safe C f (step (some (f L))) e ∧
      (0<e → Safe C f (step none) (e-1))

theorem burnSafe {t : Tree Nat (Option Bool) Nat} (s : Safe C reply t e) :
    ∀ L∈trace reply (Retry.burn e t), 1≤L ∧ L≤2*C+1 := by
  induction t generalizing e with
  | stop => simp [Retry.burn,trace]
  | ask q step ih =>
    cases e with
    | zero =>
      intro L h
      rcases List.mem_cons.mp h with rfl|h
      · exact s.1
      exact ih _ s.2.1 _ h
    | succ e => exact ih _ (s.2.2 (by omega))

theorem repeatSafe {t : Tree Nat Bool Nat}
    (s : ∀ L∈trace reply t, 1≤L ∧ L≤2*C+1) :
    Safe C reply (Retry.repeatAsk 0 k t) e := by
  induction k generalizing t e with
  | zero => cases t <;> trivial
  | succ k ih =>
    cases t with
    | stop => trivial
    | ask q step =>
      exact ⟨s q (by simp [trace]),ih (fun _ a => s _ (List.mem_cons_of_mem q a)),
        fun _ => ih s⟩

#print axioms burnSafe
#print axioms repeatSafe
end HistoryPairRetry
end Envelope
