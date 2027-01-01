import RookMinimum
import ProfileNine
namespace Rook
variable {M n i j k l : Nat} {bs cs : List Probe}

open Shared Shared.Profiles Shared.Profiles.Linear Shared.Profiles.Rect

def column (n i : Nat) : Mask (Fin n) := fun j => j.val≠i

def system (n : Nat) : List (Mask (Fin n)) :=
  truth _::(List.finRange n).map (fun i => fun j => j≠i)

def pair (M n : Nat) (p : Probe) := (column M p.1,column n p.2)

theorem inSystem {t : Mask (Fin n)} : t∈system n ↔ ∃ i, column n i=t := by
  have e (x : Fin n) : column n x.val=(fun j => j≠x) := by
    funext j
    exact propext (not_congr ⟨Fin.ext,congrArg Fin.val⟩)
  have u (x : Nat) (h : n≤x) : column n x=truth _ := by
    funext j
    exact propext (iff_of_true (by unfold column;omega) trivial)
  constructor
  · intro m
    rcases List.mem_cons.mp m with rfl|k
    · exact ⟨n,u n (Nat.le_refl n)⟩
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp k
    exact ⟨_,e j⟩
  rintro ⟨i,rfl⟩
  by_cases h : i<n
  · exact List.mem_cons_of_mem _ (List.mem_map.mpr ⟨⟨i,h⟩,List.mem_finRange _,(e _).symm⟩)
  exact List.mem_cons.mpr (Or.inl (u i (by omega)))

theorem full (x y : Fin n) : same (allOf (system n)) x y ↔ x=y := by
  constructor
  · intro r
    apply Fin.ext
    exact Classical.byContradiction fun d => (r (column n x.val)
      (inSystem.mpr ⟨_,rfl⟩)).mpr (Ne.symm d) rfl
  rintro rfl
  exact fun _ _ => Iff.rfl

theorem valid (M n : Nat) (bs : List Probe) : fits (system M) (system n) (bs.map (pair M n)) := by
  intro p m
  obtain ⟨q,_,rfl⟩ := List.mem_map.mp m
  exact ⟨inSystem.mpr ⟨_,rfl⟩,inSystem.mpr ⟨_,rfl⟩⟩

theorem encode {ls : List (Mask (Fin M) × Mask (Fin n))}
    (v : fits (system M) (system n) ls) : ∃ bs : List Probe, bs.map (pair M n)=ls := by
  induction ls with
  | nil => exact ⟨[],rfl⟩
  | cons p ls ih =>
    obtain ⟨a,b⟩ := v p (by simp)
    obtain ⟨i,x⟩ := inSystem.mp a
    obtain ⟨j,y⟩ := inSystem.mp b
    obtain ⟨bs,k⟩ := ih (fun _ m => v _ (by simp [m]))
    exact ⟨(i,j)::bs,by rw [List.map_cons,k];simp [pair,x,y]⟩

theorem neg (p : Probe) (x : Fin M) (y : Fin n) :
    rect (pair M n p) (x,y) ↔ ¬seen p x.val y.val := by
  simp [rect,pair,column,seen,not_or,eq_comm]

theorem readsLaw :
    reads (system M) (system n) (bs.map (pair M n)) ↔ grid M n bs := by
  constructor
  · intro r x y z w a b c d e
    have p := r (⟨x,a⟩,⟨y,b⟩) (⟨z,c⟩,⟨w,d⟩) (by
      intro t m
      obtain ⟨q,k,rfl⟩ := List.mem_map.mp m
      rw [neg,neg]
      exact not_congr (e _ k))
    exact ⟨congrArg Fin.val ((full _ _).mp p.1),congrArg Fin.val ((full _ _).mp p.2)⟩
  rintro h ⟨x,y⟩ ⟨z,w⟩ r
  have e := h _ _ _ _ x.isLt y.isLt z.isLt w.isLt (by
    intro p m
    have k := r _ (List.mem_map_of_mem (f:=pair M n) m)
    rw [neg,neg] at k
    exact ⟨fun u => Classical.byContradiction fun d => k.mpr d u,
      fun u => Classical.byContradiction fun d => k.mp d u⟩)
  exact ⟨(full _ _).mpr (Fin.ext e.1),(full _ _).mpr (Fin.ext e.2)⟩

theorem product (n k : Nat) :
    (∃ ls, fits (system n) (system n) ls ∧ reads (system n) (system n) ls ∧ ls.length≤k)
      ↔ min (3*n/2) (2*n-2)≤k := by
  constructor
  · rintro ⟨ls,v,r,w⟩
    obtain ⟨bs,rfl⟩ := encode v
    rw [List.length_map] at w
    exact Nat.le_trans (lower (readsLaw.mp r)) w
  intro l
  obtain ⟨a,b,_⟩ := minimum n
  exact ⟨_,valid n n _,readsLaw.mpr a,by simpa [b] using l⟩

theorem nineBest :
    ∀ bs, fits Six.tests Six.tests bs → reads Six.tests Six.tests bs → 9≤bs.length := by
  intro bs a b
  have e := (product 6 bs.length).mp ⟨bs,a,b,Nat.le_refl _⟩
  exact e

#print axioms product
#print axioms nineBest
end Rook
