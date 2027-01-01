import TransitionGap
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

theorem rounding (x y : Int) (u : 0≤x) (p : 0<y) :
    ∃ d : Nat, 0<d ∧ x≤d*y ∧ d*y≤x+y := by
  have v := Int.ediv_nonneg u (Int.le_of_lt p)
  have h := Int.emod_def x y
  have l := Int.emod_nonneg x (Int.ne_of_gt p)
  have r := Int.emod_lt_of_pos x p
  refine ⟨(x/y).toNat+1,by omega,?_⟩
  rw [Int.natCast_succ,Int.toNat_of_nonneg v]
  grind

theorem fill (r : Nat) (h : 14≤r) : ∃ m j, 0<m ∧ j≤3 ∧ 4*m+3*j=r := by
  refine ⟨(r-3*((3*r)%4))/4,(3*r)%4,?_⟩
  omega

theorem existsDesign (t : 64≤T) (w : late T b) : ∃ m j d, Design T b m j d := by
  have p : 0<hi T b := Int.pow_pos (by omega)
  obtain ⟨d,y,l,u⟩ := rounding (4*(T:Int)*lo T 4 b) (hi T b)
    (Int.mul_nonneg (by omega) (pos T 4 b)) p
  have a : 64*lo T 4 b≤hi T b := by
    unfold late at w
    have := falls (T:=T) (b:=b) (show 2≤4 by decide)
    omega
  have z : 16*(d:Int)≤T+16 := by
    apply Int.le_of_mul_le_mul_right (a:=hi T b) _ p
    have := Int.mul_le_mul_of_nonneg_left a (Int.natCast_nonneg T)
    grind
  obtain ⟨m,j,h,q,r⟩ := fill (T-10*d) (by omega)
  exact ⟨m,j,d,h,q,y,by omega,l,u⟩

#print axioms existsDesign
end Transition
end Marginal
end Occupancy
