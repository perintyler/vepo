import SparseWeights
import DualLaw
namespace Exterior
namespace Packing
open Pivot
variable {α : Type} {xs : List α} {ps : Counts.System α} {ys : List Nat}
  {rs us : List Vec} {x v r : Vec} {n i : Nat}

def total : Counts.Rule α := ⟨fun _ => 1,1⟩

theorem positiveSum (a : ∀ j, j<xs.length → 0≤v j) (t : i<xs.length) (p : 0<v i) :
    0 < dot xs.length v (columns (fun _ => 1) xs) := by
  induction xs generalizing i v with
  | nil => contradiction
  | cons x xs ih =>
    have g (j) (e : j<xs.length) : 0 ≤ tail v j := a (j+1) (Nat.succ_lt_succ e)
    change 0 < v 0*1 + dot xs.length (tail v) (columns (fun _ => 1) xs)
    have h := a 0 (by simp)
    cases i with
    | zero =>
      have w : 0 ≤ dot xs.length (tail v) (columns (fun _ => 1) xs) := by
        rw [← recover _ g]
        have y := Counts.Dual.mono (f:=fun _ => 0) (g:=fun _ => 1) (xs:=xs)
          (ys:=read xs.length (tail v)) (by simp)
        rw [Counts.Dual.zero] at y
        exact y
      omega
    | succ i =>
      have := ih g (Nat.lt_of_succ_lt_succ t) p
      omega

theorem down (e : v 0=0) (z : dot (xs.length+1) v (coeff xs total) = 0)
    (h : 0 < dot (xs.length+1) v r) :
    ∃ i, i<xs.length+1 ∧ v i<0 := by
  apply Classical.byContradiction
  intro no
  have a (j) (l : j<xs.length) : 0 ≤ tail v j :=
    Int.le_of_not_gt (fun t => no ⟨_,Nat.succ_lt_succ l,t⟩)
  have b (j) (l : j<xs.length+1) : v j=0 := by
    cases j with
    | zero => exact e
    | succ i =>
      have t := Nat.lt_of_succ_lt_succ l
      have s := a i t
      change tail v i=0
      by_cases g : 0<tail v i
      · have := positiveSum a t g
        change v 0 * (-1) + dot xs.length (tail v) (columns (fun _ => 1) xs)=0 at z
        omega
      omega
  rw [vanishes b] at h
  omega

theorem orientRow (h : det n (unit 0::r::rs) ≠ 0) (l : 0<n) :
    ∃ v : Vec, v 0=0 ∧ Perp n v rs ∧ 0<dot n v r := by
  let v := cross n (unit 0::rs)
  have a : Perp n v (unit 0::rs) := normal n _
  have p : v 0=0 := (eval v l).symm.trans (a _ (by simp))
  have e : dot n v r ≠ 0 := by
    rw [switch,cofactor,dotSymm] at h
    exact fun g => h (by change -dot n v r=0;omega)
  by_cases t : 0 < dot n v r
  · exact ⟨v,p,fun _ m => a _ (List.mem_cons_of_mem _ m),t⟩
  refine ⟨scale (-1) v,by simp [scale,p],fun y m => ?_,?_⟩
  · rw [dotScale,a _ (List.mem_cons_of_mem _ m),Int.mul_zero]
  rw [dotScale];omega

#print axioms down
#print axioms orientRow
end Packing
end Exterior
