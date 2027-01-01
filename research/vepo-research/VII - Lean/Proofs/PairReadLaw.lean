import PairInformation
namespace Envelope
namespace HistoryPairRead
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript
variable {F f D : Nat → Nat} {C lo hi fuel : Nat} {reply : Nat → Bool} {U : Extension}

def depth (C : Nat) := if C≤1 then 0 else (2*C-2).log2+1

theorem depthLaw : depth C≤fuel ↔ 2*C-1≤2^fuel := by
  unfold depth
  split
  · have := Nat.two_pow_pos fuel
    omega
  rw [← Nat.lt_iff_add_one_le,Nat.log2_lt (by omega)]
  omega

theorem law : (∃ t, Solves C fuel t) ↔ depth C≤fuel :=
  ⟨fun ⟨_,p⟩ => depthLaw.mpr (HistoryPairRead.necessary p),
   fun l => ⟨_,HistoryPairRead.sufficient (depthLaw.mp l)⟩⟩

def strategy (C x y c : Nat) := plan C x y c (depth C)

theorem achieves (C : Nat) : Solves C (depth C) (strategy C) :=
  HistoryPairRead.sufficient (depthLaw.mp (Nat.le_refl _))

theorem endpoint :
    readout (fun _ => false) (strategy 3 0 1 2)=6 ∧
    trace (fun _ => false) (strategy 3 0 1 2)=[6,7] ∧
    depth 3=3 := by
  decide +kernel

#print axioms depthLaw
#print axioms law
#print axioms achieves
#print axioms endpoint
end HistoryPairRead
end Envelope
