import TransitionEarly
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

noncomputable def level (T b : Nat) :=
  min T ((hi T b)/(lo T 4 b)).toNat

theorem floor (t : 64≤T) :
    let a := lo T 4 b
    let c := hi T b
    let z := (c/a).toNat
    0<z ∧ (z:Int)*a≤c ∧ c<((z:Int)+1)*a := by
  intro a c z
  have p : 0<a := Int.pow_pos (by omega)
  have q : a≤c := falls (show 1≤4 by decide)
  have e := Int.emod_def c a
  have h := Int.emod_nonneg c (Int.ne_of_gt p)
  have n := Int.emod_lt_of_pos c p
  have k : 0<c/a := by
    apply Classical.byContradiction
    intro g
    have l : c/a≤0 := by omega
    have := Int.mul_nonpos_of_nonneg_of_nonpos (Int.le_of_lt p) l
    omega
  have m : (z:Int)=c/a := Int.toNat_of_nonneg (Int.le_of_lt k)
  rw [m]
  exact ⟨by omega,by grind⟩

theorem rate (t : 64≤T) (h : hi T b≤(n:Int)*lo T 4 b) : level T b≤n := by
  have p : 0<lo T 4 b := Int.pow_pos (by omega)
  have y := Int.le_of_mul_le_mul_right (Int.le_trans (floor (b:=b) t).2.1 h) p
  unfold level
  omega

theorem scaleLower (t : 64≤T) (w : requirement T b n) : level T b≤240*n := by
  rcases w with h|h
  · unfold level;omega
  apply rate t
  simpa using h

#print axioms scaleLower
end Transition
end Marginal
end Occupancy
