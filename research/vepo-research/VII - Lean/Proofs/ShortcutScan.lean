import ShortcutOrder
namespace Envelope
namespace HistoryShortcuts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem sufficient (h : Names I B n F r) (l : (n-1)*(n-2)/2≤k) :
    HistoryShortcuts.Tests I B k r (scan (HistoryShortcuts.schedule F n)) := by
  rintro A D f g ⟨b,s,c,o,t⟩ ⟨b',s',c',o',t'⟩ m m'
  obtain ⟨v,a,z⟩ := scanLaw f g (HistoryShortcuts.schedule F n)
  rw [v,fullKey b b' s s' c c']
  rw [HistoryShortcuts.schedule,List.length_map,countLaw] at a
  refine ⟨?_,Nat.le_trans a l,?_⟩
  · constructor
    · intro u x y p q e
      by_cases w : r x+1<r y
      · rw [← observed m p q,← observed m' p q]
        exact u (x,y) ((HistoryShortcuts.listed h).mpr ⟨p,q,w⟩)
      rw [← HistoryClosed.detect b s p q e,← HistoryClosed.detect b' s' p q e]
      exact ⟨fun i => t' _ _ p q (by have := o _ _ p q i;omega),
        fun i => t _ _ p q (by have := o' _ _ p q i;omega)⟩
    intro j
    rintro ⟨x,y⟩ i
    obtain ⟨p,q,e⟩ := (HistoryShortcuts.listed h).mp i
    have a : x≠y := by rintro rfl;omega
    exact (observed m p q).trans ((j x y p q a).trans (observed m' p q).symm)
  intro q i
  obtain ⟨⟨x,y⟩,p,rfl⟩ := z _ i
  obtain ⟨x',y',_⟩ := (HistoryShortcuts.listed h).mp p
  have ok : Allowed I (HistoryEdgeCount.ask (x,y)) :=
    ⟨x',y',by simp [HistoryEdgeCount.ask,HistoryPairRead.length]⟩
  exact ⟨ok,ok⟩

#print axioms sufficient
end HistoryShortcuts
end Envelope
