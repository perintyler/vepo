import CountProfile
namespace Envelope
namespace HistoryCounts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

def Pos (p : Word) := ∀ i∈p, 0<i
def entry (p : Word) (i : Nat) := p[i]?.getD 0
def blocks (p : Word) :=
  (List.range p.length).flatMap fun i => List.replicate (entry p i) i

theorem allCounts (w : Word) : Pos (counts w) := by
  intro i t
  obtain ⟨x,p,rfl⟩ := List.mem_map.mp t
  exact List.count_pos_iff.mpr (List.mem_eraseDups.mp p)

theorem total (w : Word) : (counts w).sum=w.length := by
  have e : (w.eraseDups.flatMap fun i => List.replicate (w.count i) i).Perm w := by
    apply List.perm_iff_count.mpr
    intro i
    rw [HistoryBinary.atLabel (fun j => w.count j) (Arms.distinct _)]
    by_cases h : i∈w
    · simp [h]
    simp [h,List.count_eq_zero_of_not_mem h]
  simpa [List.length_flatMap,counts] using e.length_eq

theorem entries (p : Word) : (List.range p.length).map (entry p)=p := by
  apply List.ext_getElem (by simp)
  intro i _ h
  rw [List.getElem_map,List.getElem_range,entry,List.getElem?_eq_getElem h]
  rfl

theorem positions (p : Word) : (blocks p).length=p.sum := by
  simp [blocks,List.length_flatMap,entries]

theorem occursAt (a : Pos w) : i∈blocks w ↔ i∈List.range w.length := by
  rw [← List.count_pos_iff,blocks,HistoryBinary.atLabel (entry w) List.nodup_range]
  by_cases e : i∈List.range w.length
  · have h := List.mem_range.mp e
    simp [e,entry,List.getElem?_eq_getElem h,a _ (List.getElem_mem h)]
  simp [e]

theorem realize (a : Pos w) : (counts (blocks w)).Perm w := by
  have h : (blocks w).eraseDups.Perm (List.range w.length) := by
    apply (List.perm_ext_iff_of_nodup (Arms.distinct _) List.nodup_range).mpr
    simp [occursAt a]
  have r := h.map fun i => (blocks w).count i
  have e : (List.range w.length).map (fun i => (blocks w).count i)=w := by
    refine Eq.trans (List.map_congr_left ?_) (entries w)
    intro i t
    rw [blocks,HistoryBinary.atLabel (entry w) List.nodup_range,ite_eq_left t]
  rw [e] at r
  exact r

#print axioms total
#print axioms entries
#print axioms positions
#print axioms realize
end HistoryCounts
end Envelope
