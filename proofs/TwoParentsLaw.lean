import TwoParentsResult
namespace Envelope
namespace HistoryTwoParents
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Tests (I : Nat → Prop) (B k : Nat) (r : Nat → Nat) (t : Tester) :=
  ∀ (A D : Nat → Nat → Prop) (f g : Reader),
    Line I B r A → Line I B r D → Sparse I r A → Sparse I r D →
    HistoryEdgeCount.Has I B (row I A) f → HistoryEdgeCount.Has I B (row I D) g →
    Valid I f g k (Substitutable I (row I A) (row I D)) t

theorem law (h : Names I B 5 F r) :
    HistoryTwoParents.Tests I B 5 r (HistoryTwoParents.check (F 0) (F 1) (F 2) (F 3) (F 4)) := by
  intro A D f g l d s t m o
  obtain ⟨p,a⟩ := h.1 0 (by decide)
  obtain ⟨q,b⟩ := h.1 1 (by decide)
  obtain ⟨u,c⟩ := h.1 2 (by decide)
  obtain ⟨v,x⟩ := h.1 3 (by decide)
  obtain ⟨w,y⟩ := h.1 4 (by decide)
  have z := HistoryTwoParents.result h l d s t m o p q u v w
    (by omega) (by omega) (by omega) (by omega)
  exact HistoryTwoParents.replace z (allEdges h l d m o)

theorem contrast (h : Names I B 5 F r) :
    (∃ t, HistoryTwoParents.Tests I B 5 r t) ∧ ¬∃ t, HistoryShortcuts.Tests I B 5 r t := by
  refine ⟨⟨_,HistoryTwoParents.law h⟩,?_⟩
  rw [HistoryShortcuts.law h]
  decide +kernel

#print axioms law
#print axioms contrast
end HistoryTwoParents
end Envelope
