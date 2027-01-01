import RookWide
namespace Rook
variable {M n i j k l : Nat} {bs cs : List Probe}

open Shared.Profiles.Rect

theorem rectangle (q : 0<n) (s : n≤M) :
    (∃ ls, fits (system M) (system n) ls ∧ reads (system M) (system n) ls ∧ ls.length≤k)
      ↔ price M n≤k := by
  constructor
  · rintro ⟨ls,v,r,w⟩
    obtain ⟨bs,rfl⟩ := encode v
    rw [List.length_map] at w
    exact Nat.le_trans (necessary (by omega) q (readsLaw.mp r)) w
  intro l
  obtain ⟨a,b,_⟩ := best q s
  exact ⟨_,valid M n _,readsLaw.mpr a,by simpa [b] using l⟩

#print axioms rectangle
end Rook
