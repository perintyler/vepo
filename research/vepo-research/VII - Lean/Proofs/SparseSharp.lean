import ParityRoutes
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}
namespace Parity

theorem missing {n : Nat} {x : Bits (n+1)} (h : Sparse false n x) :
    ∃ i, x i=false := by
  obtain ⟨js,b,p⟩ := h
  apply Classical.byContradiction
  intro no
  have l := (List.nodup_finRange (n+1)).length_le_of_subset (l₂:=js)
    (fun i _ => Classical.byContradiction fun t => no ⟨i,p i t⟩)
  rw [List.length_finRange] at l
  omega

theorem live (n : Nat) (b : Bool) : (routes (choices (n+1) b)).length=2^n := by
  simp [routes,choices,sized]

theorem fooled (n : Nat) (x : Bits (n+1)) (s : Sparse false n x) :
    (samples (routes (choices (n+1) true)) x).Perm
    (samples (routes (choices (n+1) false)) x) := by
  rw [realized,realized]
  exact cancelPair x (missing s)

theorem sees (n : Nat) : Views (Fin n) Bool n (Eq (full n)) := by
  refine ⟨List.finRange n,by simp,(List.finRange n).map (full n),?_⟩
  funext x
  apply propext
  exact ⟨fun h => h ▸ rfl, fun e =>
    funext fun i => (List.map_eq_map_iff.mp e i (List.mem_finRange i)).symm⟩

theorem allOnes (n : Nat) (b : Bool) :
    Hit (fun y => y∈samples (routes (choices n b)) (full n)) (Eq (full n)) ↔ b=true := by
  have e : mask (full n)=id := by funext v i; simp [mask,full]
  simp [Hit,realized,e,present]

theorem sharp (n : Nat) :
    (∀ x, Sparse false n x → sameAt (Views (Fin (n+1)) Bool (n+1))
      (routes (choices (n+1) true)) (routes (choices (n+1) false)) x) ∧
    ¬sameAt (Views (Fin (n+1)) Bool (n+1))
      (routes (choices (n+1) true)) (routes (choices (n+1) false)) (full (n+1)) := by
  constructor
  · intro x s p _
    rw [live,live]
    exact congrArg (fun v => v * 2^n) ((fooled n x s).filter _).length_eq
  · intro h
    have e := congrArg (fun m => 0<m) (h _ (sees (n+1)))
    have u : 0<2^n := Nat.pow_pos (by decide)
    simp [live,Nat.mul_pos_iff_of_pos_right,u,total,allOnes] at e

#print axioms sharp
end Parity
end Orbit
end Menus

