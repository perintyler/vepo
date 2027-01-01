import RareMenu
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Rare
variable {m i : Nat} {us vs : List Nat}

open BinaryMenu

theorem sameInfo (m : Nat) :
    (encoded m left).length=2*m+10 ∧ (encoded m right).length=2*m+10 ∧
    Bounded (encoded m left) 4 ∧ Bounded (encoded m right) 4 ∧
    (Cache.pack id (encoded m left)).Perm (Cache.pack id (encoded m right)) ∧
    occupancy (encoded m left) 2=occupancy (encoded m right) 2 := by
  rw [(realize (Or.inl rfl) m).2.2,(realize (Or.inr rfl) m).2.2]
  have h : Embeds (label m) := inject _ _
  refine ⟨by rw [List.length_map,List.length_append,size];rfl,
    by rw [List.length_map,List.length_append,size];rfl,
    limit h (boundedBy (separateLeft m) bounds.1).1,
    limit h (boundedBy (separateRight m) bounds.2).1,?_,?_⟩
  · rw [renamed h,renamed h];exact (identity m).2.map _
  rw [transfer h,transfer h,second,second,(identity m).1,List.length_append,List.length_append]
  rfl

theorem menuHard {seeds : List Z} {estimate : List (Record Word) → Z → Int × Int}
    (w : late (2*m+10) b) (p : 0<seeds.length)
    (u : succeeds (report (encoded m left)) n seeds estimate (gain (encoded m left) b))
    (v : succeeds (report (encoded m right)) n seeds estimate (gain (encoded m right) b)) :
    2*m+10≤30*n := by
  rw [(realize (Or.inl rfl) m).2.2,List.map_append] at u
  rw [(realize (Or.inr rfl) m).2.2,List.map_append] at v
  have h : Embeds (label m) := inject _ _
  have a := sampleLaw (n:=n) (noOverlap m (separateLeft m)) (noOverlap m (separateRight m))
    (b:=b) (by rw [← List.map_append,← List.map_append,mapGain h,mapGain h];exact conflict w)
    (by rw [List.length_map,List.length_map];rfl)
    (by rw [List.length_map,List.length_map,show left.length=10 from rfl];omega) p u v
  rw [List.length_map,List.length_map,size,show left.length=10 from rfl] at a
  omega

#print axioms sameInfo
#print axioms menuHard
end Rare
end Marginal
end Occupancy
