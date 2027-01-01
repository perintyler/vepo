import PairBatchLower
namespace Envelope
namespace HistoryPairRetry
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

theorem fixedLaw : (∃ qs dec, Fixed C e k qs dec) ↔ (2*C-2)*(e+1)≤k := by
  refine ⟨?_,fun l => ⟨_,_,batch l⟩⟩
  rintro ⟨qs,dec,p⟩
  by_cases a : C≤1
  · rw [show 2*C-2=0 by omega,Nat.zero_mul];omega
  obtain ⟨H,h,u,c,d⟩ := HistoryPairRead.realize (C:=C) (n:=2) (by omega) (by omega)
  have t := (p _ _ _ _ _ _ _ _ h u c (by simp [Visible]) (by simp [Visible]) (by decide)
    d (standard h u d)).1
  have r : ∀ j∈List.range' 4 (2*C-2), e<(qs 0 1 2).count j := by
    intro j m
    obtain ⟨i,l,rfl⟩ := List.mem_range'.mp m
    rw [show 4+1*i=i+2+2 by omega]
    exact boundary p (by omega) (by omega)
  have := countLength r (List.nodup_range' ..)
  rw [List.length_range'] at this
  exact Nat.le_trans this t

def attempts (C e : Nat) := if C≤1 then 0 else depth C+e

theorem adaptiveLaw : (∃ t, Handles C e k t) ↔ attempts C e≤k := by
  rw [adaptive]
  unfold attempts depth
  split <;> omega

theorem exampleLaw :
    attempts 5 2=6 ∧ (queries 5 2 0 1 2).length=24 ∧
    read 2 1 0 1 2 [none,some false,some true,some true]=some 3 ∧
    read 2 1 0 1 2 [some false,none,some false,some false]=some 4 := by
  decide +kernel

#print axioms fixedLaw
#print axioms adaptiveLaw
#print axioms exampleLaw
end HistoryPairRetry
end Envelope
