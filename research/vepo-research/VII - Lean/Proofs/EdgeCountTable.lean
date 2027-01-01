import EdgeCountList
namespace Envelope
namespace HistoryEdgeCount
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

abbrev Ask := Pair × Nat
abbrev Reader := Ask → Nat
abbrev Tester := Tree (Ask × Ask) (Nat × Nat) Bool

def Allowed (I : Nat → Prop) (q : Ask) := I q.1.1 ∧ I q.1.2 ∧ 1≤q.2

def Has (I : Nat → Prop) (B : Nat) (H : Row) (r : Reader) :=
  ∀ q, Allowed I q → Probe H B q.1.1 q.1.2 (r q) q.2

def joint (f g : Reader) (q : Ask × Ask) := (f q.1,g q.2)

def Tests (I : Nat → Prop) (B k : Nat) (t : Tester) :=
  ∀ (A F : Nat → Nat → Prop) (f g : Reader),
    Rewire.Box I A B → Rewire.Box I F B → DAG A → DAG F → Closed I A → Closed I F →
    HistoryEdgeCount.Has I B (row I A) f → HistoryEdgeCount.Has I B (row I F) g →
    ((readout (joint f g) t=true ↔ Substitutable I (row I A) (row I F)) ∧
      (trace (joint f g) t).length≤k ∧
      ∀ q∈trace (joint f g) t, Allowed I q.1 ∧ Allowed I q.2)

theorem existsTable (h : Bound I H B) (u : UnitRows I H) :
    ∃ f, HistoryEdgeCount.Has I B H f := by
  classical
  have a : ∀ q : Ask, ∃ c, Allowed I q → Probe H B q.1.1 q.1.2 c q.2 := by
    rintro ⟨⟨x,y⟩,k⟩
    by_cases t : ∃ c, c≠x ∧ Probe H B x y c k
    · obtain ⟨c,_,r⟩ := t
      exact ⟨c,fun _ => r⟩
    refine ⟨x,?_⟩
    rintro ⟨p,q,l⟩
    exact (baseline h u p q l).mpr (fun c z r => t ⟨c,z,r⟩)
  exact ⟨fun q => Classical.choose (a q),fun q => Classical.choose_spec (a q)⟩

#print axioms existsTable
end HistoryEdgeCount
end Envelope
