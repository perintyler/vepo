import ShortcutDrop
namespace Envelope
namespace HistoryShortcuts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem necessary {t : Tester} (h : Names I B n F r) (s : HistoryShortcuts.Tests I B k r t) :
    (n-1)*(n-2)/2≤k := by
  have v : Line I B r (saturated I r) := line h (fun _ => trivial)
  obtain ⟨f,p⟩ := existsTable (Rewire.cut v.1) (Rewire.units ..)
  obtain ⟨a,b,c⟩ := s _ _ _ _ v v p p
  have u := a.mpr (fun _ _ _ _ _ _ => ⟨rfl,fun _ => Iff.rfl,fun _ => Iff.rfl⟩)
  let index := fun q : Ask × Ask => tag r q.2.1.1 q.2.1.2
  have all : gaps n ⊆ (trace (joint f f) t).map index := by
    rintro ⟨i,j⟩ w
    obtain ⟨o,l⟩ := gapMem.mp w
    have d := alt h o
    obtain ⟨g,q⟩ := existsTable (Rewire.cut d.1) (Rewire.units ..)
    apply Classical.byContradiction
    intro miss
    have eq : readout (joint f f) t=readout (joint f g) t := by
      apply Transcript.stable
      intro e y
      exact Prod.ext rfl (unchanged h o p q (c e y).2
        (fun z => miss (List.mem_map.mpr ⟨e,y,z⟩)))
    exact changes h o l ((s _ _ _ _ v d p q).1.mp (eq.symm.trans u))
  have y := (gapUnique n).length_le_of_subset all
  rw [countLaw,List.length_map] at y
  exact Nat.le_trans y b

theorem law (h : Names I B n F r) :
    (∃ t, HistoryShortcuts.Tests I B k r t) ↔ (n-1)*(n-2)/2≤k :=
  ⟨fun ⟨_,s⟩ => HistoryShortcuts.necessary h s,
    fun l => ⟨_,HistoryShortcuts.sufficient h l⟩⟩

#print axioms necessary
#print axioms law
end HistoryShortcuts
end Envelope
