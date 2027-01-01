import CountEnum
namespace Envelope
namespace HistoryCounts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

def candidates (k d : Nat) :=
  ((tuples k d).map blocks).filter (fun w => !balanced w)

theorem blockWidth (a : Pos w) : width (blocks w)=w.length := by
  simpa [counts,width] using (realize a).length_eq

theorem candidate (h : 2≤k) (l : k<d) :
    Part (candidates k d) (Top k d) := by
  intro w p
  obtain ⟨x,y⟩ := List.mem_filter.mp p
  obtain ⟨v,z,rfl⟩ := List.mem_map.mp x
  obtain ⟨e,a,b⟩ := tuple.mp z
  have g := blockWidth a
  refine ⟨mixedLaw.mp (by change 2≤width _;omega),by omega,by rwa [positions],?_⟩
  intro _ r
  simp [balance.mpr r] at y

theorem copy (b : Mixed w) : Profile (blocks (counts w)) w := by
  have m : Mixed (blocks (counts w)) := by
    apply mixedLaw.mp
    change 2≤width _
    rw [blockWidth (allCounts w),counts,List.length_map]
    exact mixedLaw.mpr b
  rw [byCounts m b,positions,total]
  exact (realize (allCounts w)).map _

theorem enough (l : k<d) (p : Top k d w) :
    ∃ u∈candidates k d, Profile u w := by
  have a : (counts w).length=k := by
    simpa [counts,width,Nat.min_eq_left (Nat.le_of_lt l)] using p.2.1
  have b : counts w∈tuples k d :=
    tuple.mpr ⟨a,allCounts w,by rw [total];exact p.2.2.1⟩
  refine ⟨_,List.mem_filter.mpr ⟨List.mem_map_of_mem b,?_⟩,copy p.1⟩
  have m : Mixed (blocks (counts w)) := mixedLaw.mp (by
    change 2≤width _
    rw [blockWidth (allCounts w),counts,List.length_map]
    exact mixedLaw.mpr p.1)
  have n : balanced (blocks (counts w))≠true := fun r =>
    p.2.2.2 l (uniformOf p.1 (balance.mp r) (copy p.1) m)
  simp [n]

#print axioms candidate
#print axioms copy
#print axioms enough
end HistoryCounts
end Envelope
