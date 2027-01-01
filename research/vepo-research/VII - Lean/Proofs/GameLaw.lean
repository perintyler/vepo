import GameWitness
namespace Occupancy
namespace Game
open Batch Counts
variable {I J : Type} {rows : List I} {cols : List J} {M : I → J → Int} {ys : List Nat}

def decideGame (rows : List I) (cols : List J) (M : I → J → Int) :=
  (solve cols (rules rows M)).isSome

theorem yes : decideGame rows cols M=true ↔ mixed rows cols M := by
  rw [decideGame,exactLaw]
  constructor
  · rintro ⟨_,p⟩;exact positive p
  intro p
  apply Classical.byContradiction
  intro h
  obtain ⟨_,q⟩ := Dual.farkas.mpr h
  exact exclusive p (negative q)

theorem no : decideGame rows cols M=false ↔ prior rows cols M := by
  constructor
  · intro h
    have t : ¬∃ ys, Solves cols ys (rules rows M) := by
      rw [← exactLaw]
      unfold decideGame at h
      simp [h]
    obtain ⟨_,q⟩ := Dual.farkas.mpr t
    exact negative q
  intro q
  exact Bool.eq_false_iff.mpr (fun e => exclusive (yes.mp e) q)

theorem ville : mixed rows cols M ↔ ¬prior rows cols M := by
  rw [← yes,← no]
  simp

theorem againstAll : mixed rows cols M ↔
    ∀ l, l⊆rows → ∃ j∈cols, 0≤add l (fun i => M i j) := by
  rw [ville]
  constructor
  · intro p l m
    apply Classical.byContradiction
    intro h
    exact p ⟨l,m,fun j t => Int.lt_of_not_ge (fun w => h ⟨j,t,w⟩)⟩
  intro h p
  obtain ⟨l,m,q⟩ := p
  obtain ⟨j,t,w⟩ := h l m
  exact Int.not_le.mpr (q j t) w

#print axioms ville
#print axioms againstAll
end Game
end Occupancy
