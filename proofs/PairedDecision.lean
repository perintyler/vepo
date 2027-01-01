import PairAttempts
namespace Envelope
namespace HistoryPaired
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

abbrev Test := Tree Nat (Bool × Bool) Bool

def both (f g : Nat → Bool) (L : Nat) := (f L,g L)

def compare : Tree Nat Bool Nat → Test
  | .stop _ => .stop true
  | .ask L step => .ask L fun b =>
      if b.1=b.2 then HistoryPaired.compare (step b.1) else .stop false

theorem positive {s : Tree Nat Bool Nat} {f g : Nat → Bool}
    (h : readout (both f g) (HistoryPaired.compare s)=true) :
    readout f s=readout g s := by
  induction s with
  | stop => rfl
  | ask L step ih =>
    simp only [HistoryPaired.compare,readout,both] at h
    by_cases v : f L=g L
    · simp only [← v,ite_true] at h
      rw [readout,readout,← v];exact ih _ h
    simp [v,readout] at h

theorem agrees {s : Tree Nat Bool Nat} {f g : Nat → Bool}
    (h : ∀ L∈trace f s, f L=g L) :
    readout (both f g) (HistoryPaired.compare s)=true := by
  induction s with
  | stop => rfl
  | ask L step ih =>
    have v := h L (by simp [trace])
    simp only [HistoryPaired.compare,readout,both,← v,ite_true]
    exact ih _ (fun _ p => h _ (List.mem_cons_of_mem L p))

theorem shorter {s : Tree Nat Bool Nat} {f g : Nat → Bool} :
    List.Sublist (trace (both f g) (HistoryPaired.compare s)) (trace f s) := by
  induction s with
  | stop => exact .slnil
  | ask L step ih =>
    simp only [HistoryPaired.compare,trace,both]
    by_cases v : f L=g L
    · simp only [← v,ite_true];exact .cons_cons _ (ih _)
    simp only [v,ite_false];exact .cons_cons _ (List.nil_sublist _)

#print axioms positive
#print axioms agrees
#print axioms shorter
end HistoryPaired
end Envelope
