import EdgeCountArc
namespace Envelope
namespace HistoryEdgeCount
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {t : Tester}

theorem necessary (p : ∀ i, I i → i<B) (h : w.Nodup) (a : ∀ i, i∈w ↔ I i)
    (s : HistoryEdgeCount.Tests I B k t) : w.length*(w.length-1)≤k := by
  obtain ⟨b,d,c⟩ := emptyGraph p
  obtain ⟨f,v⟩ := existsTable (Rewire.cut b) (Rewire.units ..)
  obtain ⟨r,l,m⟩ := s _ _ _ _ b b d d c c v v
  have u := r.mpr (fun _ _ _ _ _ _ => ⟨rfl,fun _ => Iff.rfl,fun _ => Iff.rfl⟩)
  let tag := fun q : Ask × Ask => q.2.1
  have all : pairs w ⊆ (trace (joint f f) t).map tag := by
    rintro ⟨i,j⟩ y
    obtain ⟨i',j',z⟩ := (HistoryEdgeCount.mem h).mp y
    have x := (a _).mp i'
    have y := (a _).mp j'
    obtain ⟨b',d',c'⟩ := oneGraph p x y z
    obtain ⟨g,v'⟩ := existsTable (Rewire.cut b') (Rewire.units ..)
    have e := (s _ _ _ _ b b' d d' c c' v v').1
    apply Classical.byContradiction
    intro miss
    have same : readout (joint f f) t=readout (joint f g) t := by
      apply Transcript.stable
      intro q n
      have ok := (m q n).2
      have no : q.2.1≠(i,j) := fun eq => miss (List.mem_map.mpr ⟨q,n,eq⟩)
      have fe : f q.2=q.2.1.1 := Classical.byContradiction fun w =>
        no (patternArc b v ok w (fun _ _ h => False.elim h) z)
      have ge : g q.2=q.2.1.1 := Classical.byContradiction fun w =>
        no (patternArc b' v' ok w (fun _ _ h => h) z)
      exact Prod.ext rfl (fe.trans ge.symm)
    have k' := (fullKey b b' d d' c c').mp (e.mp (same.symm.trans u))
    exact (HistoryClosed.detect b d x y z).mpr ((k' i j x y z).mpr
      ((HistoryClosed.detect b' d' x y z).mp ⟨rfl,rfl⟩))
  have q := (distinct h).length_le_of_subset all
  rw [sizeLaw,List.length_map] at q
  exact Nat.le_trans q l

#print axioms necessary
end HistoryEdgeCount
end Envelope
