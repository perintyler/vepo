import ClosedLaw
namespace Envelope
namespace HistoryEdgeCount
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

abbrev Pair := Nat × Nat

def pairs (w : Word) : List Pair :=
  w.flatMap fun x => (w.erase x).map (Prod.mk x)

theorem mem (p : w.Nodup) : (x,y)∈pairs w ↔ x∈w ∧ y∈w ∧ x≠y := by
  constructor
  · intro m
    obtain ⟨i,h,t⟩ := List.mem_flatMap.mp m
    obtain ⟨j,r,e⟩ := List.mem_map.mp t
    cases e
    have z : x≠y := by rintro rfl;exact p.not_mem_erase r
    exact ⟨h,(List.mem_erase_of_ne z.symm).mp r,z⟩
  rintro ⟨a,b,z⟩
  exact List.mem_flatMap.mpr ⟨x,a,List.mem_map.mpr ⟨y,(List.mem_erase_of_ne z.symm).mpr b,rfl⟩⟩

theorem distinct (p : w.Nodup) : (pairs w).Nodup := by
  apply List.pairwise_flatMap.mpr
  constructor
  · intro a _
    apply List.pairwise_map.mpr
    exact (p.erase a).imp (by simp)
  apply p.imp
  intro a b z x i y j e
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp i
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp j
  exact z (congrArg Prod.fst e)

theorem sizeLaw (w : Word) : (pairs w).length=w.length*(w.length-1) := by
  suffices a : ∀ v : Word, v⊆w →
      (v.flatMap fun x => (w.erase x).map (Prod.mk x)).length=v.length*(w.length-1) from
    a w (fun _ h => h)
  intro v
  induction v with
  | nil => simp
  | cons i v ih =>
    intro p
    rw [List.flatMap_cons,List.length_append,List.length_map,
      List.length_erase_of_mem (p (by simp : i∈i::v)),
      ih (fun _ t => p (List.mem_cons_of_mem _ t)),List.length_cons,Nat.succ_mul,Nat.add_comm]

#print axioms mem
#print axioms distinct
#print axioms sizeLaw
end HistoryEdgeCount
end Envelope
