import ReachFreeTie
namespace Envelope
namespace HistoryReachFree
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Complete (C d : Nat) :=
  ∀ (I : Nat → Prop) (A F : Nat → Nat → Prop) B,
    Rewire.Box I A B → Rewire.Box I F B → DAG A → DAG F →
    Ceiling C I (row I A) → Ceiling C I (row I F) →
    (Seen I (row I A) (row I F) [0,1] ↔ Sweep d B I (row I A) (row I F))

theorem failure (l : 2≤C) : ¬HistoryReachFree.Complete C d := by
  intro t
  have h := HistoryReachFree.box (on:=true)
  have g := HistoryReachFree.box (on:=false)
  have a := (t _ _ _ _ h g acyclic acyclic (arcCap l) (arcCap l)).mpr invisible
  have m : Mixed [0,1] := mixedLaw.mp (by decide)
  exact gap ((HistoryShape.law (Rewire.cut h) (Rewire.cut g) m).mp a).1

theorem law : HistoryReachFree.Complete C (2*C+2) ↔ C≤1 := by
  constructor
  · intro t
    exact Nat.le_of_not_gt fun a => failure a t
  intro a I A F B h g s t l r
  exact graphKey h g l r (HistoryReachFree.short s l a) (HistoryReachFree.short t r a)

theorem anyLength : (∃ d, HistoryReachFree.Complete C d) ↔ C≤1 := by
  refine ⟨?_,fun a => ⟨_,law.mpr a⟩⟩
  rintro ⟨_,t⟩
  exact Nat.le_of_not_gt fun a => failure a t

#print axioms failure
#print axioms law
#print axioms anyLength
end HistoryReachFree
end Envelope
