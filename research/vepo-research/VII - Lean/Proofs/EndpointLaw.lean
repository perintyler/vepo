import EndpointSearch
namespace Envelope
namespace HistoryEndpoint
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def minimum (C e d : Nat) :=
  if C≤1 then 0 else if C=2 then max e d+1 else (C-1).log2+1+e+d

theorem needTwo {s : Nat → Nat → Dual} (p : HistoryEndpoint.Tests 2 e d k s) :
    max e d<k := by
  have z := HistoryEndpoint.lower p
  have a := z 1 (by decide) 1 (by decide)
  have b := z 2 (by decide) 1 (by decide)
  have c := z 1 (by decide) 2 (by decide)
  have x := HistoryLosses.left a b
  have y := HistoryLosses.right a c
  omega

theorem need {s : Nat → Nat → Dual} (p : HistoryEndpoint.Tests C e d k s) (l : 3≤C) :
    C≤2^(k-(e+d)) := by
  have a := HistoryEndpoint.lower p
  have st : (List.range' 1 C).Pairwise (· < ·) := List.pairwise_lt_range' 1
  have b : e+d<k := by
    apply Classical.byContradiction
    intro z
    have := HistoryLosses.base st a (by omega)
    rw [List.length_range'] at this
    omega
  simpa using HistoryLosses.capacity st a b

theorem law : (∃ s, HistoryEndpoint.Tests C e d k s) ↔ HistoryEndpoint.minimum C e d≤k := by
  unfold HistoryEndpoint.minimum
  split
  · next h => exact iff_of_true ⟨_,HistoryEndpoint.tiny h⟩ (Nat.zero_le _)
  next h =>
    split
    · next z =>
      subst C
      exact ⟨fun ⟨_,a⟩ => needTwo a,fun l => ⟨_,HistoryEndpoint.two l⟩⟩
    have y : (C-1).log2+1+e+d≤k ↔ C≤2^(k-(e+d)) := by
      have := Nat.log2_lt (k:=k-(e+d)) (n:=C-1) (by omega)
      omega
    rw [y]
    exact ⟨fun ⟨_,a⟩ => need a (by omega),fun a => ⟨_,HistoryEndpoint.enough a⟩⟩

theorem exampleLaw : HistoryEndpoint.minimum 2 1 1=2 ∧
    HistoryEndpoint.minimum 3 1 1=4 ∧ attempts 2 (1+1)=4 := by
  decide +kernel

#print axioms needTwo
#print axioms need
#print axioms law
#print axioms exampleLaw
end HistoryEndpoint
end Envelope
