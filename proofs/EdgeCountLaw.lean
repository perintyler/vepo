import EdgeCountScan
namespace Envelope
namespace HistoryEdgeCount
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem sufficient (h : w.Nodup) (a : ∀ i, i∈w ↔ I i) (l : w.length*(w.length-1)≤k) :
    HistoryEdgeCount.Tests I B k (scan (pairs w)) := by
  intro A F f g b c s t u v m n
  obtain ⟨r,o,z⟩ := scanLaw f g (pairs w)
  rw [r,fullKey b c s t u v]
  rw [sizeLaw] at o
  refine ⟨?_,Nat.le_trans o l,?_⟩
  · constructor
    · intro j x y p q e
      rw [← observed m p q,← observed n p q]
      exact j (x,y) ((HistoryEdgeCount.mem h).mpr ⟨(a x).mpr p,(a y).mpr q,e⟩)
    intro j
    rintro ⟨x,y⟩ i
    obtain ⟨p,q,e⟩ := (HistoryEdgeCount.mem h).mp i
    have x' := (a x).mp p
    have y' := (a y).mp q
    exact (observed m x' y').trans ((j x y x' y' e).trans (observed n x' y').symm)
  intro q i
  obtain ⟨⟨x,y⟩,p,rfl⟩ := z _ i
  obtain ⟨x',y',_⟩ := (HistoryEdgeCount.mem h).mp p
  have ok : Allowed I (HistoryEdgeCount.ask (x,y)) :=
    ⟨(a x).mp x',(a y).mp y',by simp [HistoryEdgeCount.ask,HistoryPairRead.length]⟩
  exact ⟨ok,ok⟩

theorem law (p : ∀ i, I i → i<B) (h : w.Nodup) (a : ∀ i, i∈w ↔ I i) :
    (∃ t, HistoryEdgeCount.Tests I B k t) ↔ w.length*(w.length-1)≤k :=
  ⟨fun ⟨_,s⟩ => HistoryEdgeCount.necessary p h a s,
    fun l => ⟨_,HistoryEdgeCount.sufficient h a l⟩⟩

theorem exampleLaw :
    (∃ s, HistoryEdgeCount.Tests (fun i => i<4) 4 12 s) ∧
    (¬∃ s, HistoryEdgeCount.Tests (fun i => i<4) 4 11 s) := by
  have h := fun k => HistoryEdgeCount.law (k:=k) (B:=4) (I:=fun i => i<4)
    (fun _ p => p) (List.nodup_range : (List.range 4).Nodup) (fun _ => List.mem_range)
  rw [h,h]
  decide +kernel

#print axioms sufficient
#print axioms law
#print axioms exampleLaw
end HistoryEdgeCount
end Envelope
