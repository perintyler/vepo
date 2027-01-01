import InfiniteWidth
namespace Envelope
namespace HistoryInfinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBudgetGraph
variable {on detour : Bool}

theorem exactPlain (a : 1≤m) :
    (∃ d, Transfer d k m 1 Plain P) ↔
      ∃ r, ∀ v, Targets k P v → HistoryWidth.Small r v := by
  rw [limited a]
  constructor
  · rintro ⟨r,t⟩
    exact ⟨r,fun _ => HistoryInfinite.necessary t⟩
  rintro ⟨r,t⟩
  refine ⟨r,?_⟩
  intro v p
  obtain ⟨u,b,l,q⟩ := t _ p
  exact ⟨List.range r,⟨List.nodup_range,by simp [rangeWidth]⟩,
    generate p.1 b (by rwa [rangeWidth]) q⟩

theorem probeTarget (l : 2≤k) (r : 3≤n) :
    Targets k Plain (HistorySingle.probe n) := by
  obtain ⟨h,p,_,_,f⟩ := HistorySingle.profile r
  have b : Mixed (HistorySingle.probe n) := ⟨0,p.1,1,p.2⟩
  refine ⟨b,Nat.le_trans (HistoryInterface.capLaw.mp f) l,List.range n,
    ⟨byRange (by omega),_,List.nodup_range,.inl rfl⟩,
    decode (HistorySingle.probe n),?_⟩
  simpa only [h] using decodeRange (HistorySingle.probe n)

theorem gap (l : 2≤k) (a : 1≤m) : ¬∃ d, Transfer d k m 1 Plain Plain := by
  intro e
  obtain ⟨r,t⟩ := (exactPlain a).mp e
  obtain ⟨v,b,u,q⟩ := t _ (probeTarget l (by omega : 3≤r+3))
  obtain ⟨h,_,c,_⟩ := HistorySingle.profile (by omega : 3≤r+3)
  have := Nat.le_of_dvd b (HistorySharp.divides c q)
  omega

theorem deletionGap (d : Nat) (l : 2≤k) (a : 1≤m) :
    ¬HistoryDeepGraph.Cuts d k m 1 Plain Plain := by
  intro t
  exact HistoryInfinite.gap l a (HistoryBudgetGraph.cuts.mp ⟨d,t⟩)

#print axioms exactPlain
#print axioms probeTarget
#print axioms gap
#print axioms deletionGap
end HistoryInfinite
end Envelope
