import PairedRetry
namespace Envelope
namespace HistoryPaired
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

theorem known (l : 2≤i) (u : i≤2*C) : ∃ H, Known C Visible 3 0 1 2 H i (bit i) := by
  obtain ⟨H,h,a,c,b⟩ := HistoryPairRead.realize l u
  exact ⟨H,h,a,c,by simp [Visible],by simp [Visible],by decide,b,standard h a b⟩

theorem necessary {s : Nat → Nat → Nat → RetryTest} (p : HistoryPaired.Tests C e k s) :
    depth C≤k-e := by
  let w := List.range' 2 (2*C-1)
  have a : ∀ i∈w, ∃ H, Known C Visible 3 0 1 2 H i (bit i) := by
    intro i j
    obtain ⟨b,h,rfl⟩ := List.mem_range'.mp j
    exact known (by omega) (by omega)
  let t := Retry.burn e (s 0 1 2)
  have r : Distinguishes t w := by
    intro i h j g
    obtain ⟨H,y⟩ := a i h
    obtain ⟨G,z⟩ := a j g
    exact (Retry.first (p _ _ _ _ _ _ _ _ _ _ _ y z).1).1
  have b : Diagonal t w (k-e) := by
    intro i h
    obtain ⟨H,y⟩ := a i h
    exact (Retry.first (p _ _ _ _ _ _ _ _ _ _ _ y y).1).2
  exact depthLaw.mpr (by simpa [w] using HistoryPaired.capacity (List.nodup_range' ..) r b)

theorem law : (∃ s, HistoryPaired.Tests C e k s) ↔ attempts C e≤k := by
  rw [← adaptiveLaw,adaptive]
  exact ⟨fun ⟨_,p⟩ => HistoryPaired.necessary p,fun l => ⟨_,HistoryPaired.sufficient l⟩⟩

theorem exampleLaw :
    readout (both (bit 2) (bit 6)) (HistoryPaired.check 3 0 1 2)=false ∧
    trace (both (bit 2) (bit 6)) (HistoryPaired.check 3 0 1 2)=[6] ∧
    trace (both (bit 2) (bit 2)) (HistoryPaired.check 3 0 1 2)=[6,5,4] := by
  decide +kernel

#print axioms known
#print axioms necessary
#print axioms law
#print axioms exampleLaw
end HistoryPaired
end Envelope
