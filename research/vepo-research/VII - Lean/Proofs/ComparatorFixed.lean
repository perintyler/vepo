import ComparatorGrid
namespace Comparator
open Shared Shared.Profiles Shared.Profiles.Linear Shared.Profiles.Rect
variable {m : Nat} {ds : List Nat}

def opposite : (ds : List Nat) → Grid ds → Grid ds
  | [] => id
  | _::ds => fun y => (Fin.rev y.1,opposite ds y.2)

theorem accepts (y : Grid ds) : pass ds y (opposite ds y) := by
  induction ds with
  | nil => trivial
  | cons m ds ih => exact ⟨flipCut _,ih _⟩

theorem antisymmetric (x y : Grid ds)
    (a : pass ds x (opposite ds y)) (b : pass ds y (opposite ds x)) : x=y := by
  induction ds with
  | nil => cases x;cases y;rfl
  | cons m ds ih =>
    exact Prod.ext (Fin.ext (Nat.le_antisymm (shrinks a.1) (shrinks b.1)))
      (ih _ _ a.2 b.2)

theorem faithfulGrid {x y : Grid ds} (h : pass ds x=pass ds y) : x=y :=
  antisymmetric x y (by rw [h];exact accepts _) (by rw [← h];exact accepts _)

theorem commute (x y : Grid ds) : pass ds x y ↔ pass ds y x := by
  induction ds with
  | nil => exact Iff.rfl
  | cons m ds ih =>
    exact and_congr (by simp [cut,Nat.add_comm]) (ih _ _)

theorem rows (x y : Grid ds) : same (allOf (allTests ds)) x y ↔ x=y := by
  constructor
  · intro h
    apply faithfulGrid
    funext z
    exact propext ((commute x z).trans ((h _ (List.mem_map.mpr
      ⟨z,allStates z,rfl⟩)).trans (commute z y)))
  rintro rfl
  exact fun _ _ => Iff.rfl

theorem count (ds : List Nat) : (states ds).Nodup ∧ (states ds).length=volume ds := by
  obtain ⟨⟨p,_⟩,_,l⟩ := exactTests ds
  unfold allTests at p l
  rw [List.length_map] at l
  exact ⟨List.Pairwise.imp (fun d f => d (congrArg _ f)) (List.pairwise_map.mp p),l⟩

def recovers (ds : List Nat) (bs : List (Grid ds)) :=
  ∀ x y, (∀ z∈bs, pass ds z x ↔ pass ds z y) → x=y

theorem observables (bs : List (Grid ds)) :
    recovers ds bs ↔ identifies (allTests ds) (allOf (bs.map (pass ds))) := by
  constructor
  · intro r x y h
    exact (rows _ _).mpr (r x y (fun z m => h _ (List.mem_map_of_mem m)))
  intro r x y h
  apply (rows _ _).mp
  apply r
  intro t k
  obtain ⟨z,m,rfl⟩ := List.mem_map.mp k
  exact h z m

theorem forced (bs : List (Grid ds)) : recovers ds bs ↔ batch ds ⊆ bs := by
  obtain ⟨_,_,⟨_,h,g⟩,_⟩ := good ds
  rw [observables]
  constructor
  · intro r t m
    have b : inside (allTests ds) (allOf (bs.map (pass ds))) := by
      intro s k
      obtain ⟨z,_,rfl⟩ := List.mem_map.mp k
      exact List.mem_map_of_mem (allStates z)
    obtain ⟨z,k,l⟩ := List.mem_map.mp (g _ b r _ (List.mem_map_of_mem m))
    exact faithfulGrid l ▸ k
  intro u x y e
  apply h
  intro s k
  obtain ⟨z,m,rfl⟩ := List.mem_map.mp k
  exact e _ (List.mem_map_of_mem (u m))

theorem optimum (ds : List Nat) (k : Nat) :
    (∃ bs, recovers ds bs ∧ bs.length≤k) ↔ ds.sum≤k := by
  constructor
  · rintro ⟨bs,h,l⟩
    have e := (fixed (good ds) k).mp ⟨bs.map (pass ds),by
      intro t m
      obtain ⟨z,_,rfl⟩ := List.mem_map.mp m
      exact List.mem_map_of_mem (allStates z),(observables bs).mp h,by simpa using l⟩
    simpa [size] using e
  exact fun h => ⟨_,(forced _).mpr (fun {_} m => m),by simpa [size] using h⟩

#print axioms count
#print axioms forced
#print axioms optimum
end Comparator
