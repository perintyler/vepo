import MeanMoments
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

def sample (T n : Nat) (w : X → Int) (l : List X) : Int × Int :=
  ((T:Int)*add l w,n)

theorem sizeOfDraw (m : ys∈draws xs n) : ys.length=n := by
  induction n generalizing ys with
  | zero =>
    obtain rfl := List.mem_singleton.mp m
    rfl
  | succ n ih =>
    obtain ⟨_,_,h⟩ := List.mem_flatMap.mp m
    obtain ⟨_,t,rfl⟩ := List.mem_map.mp h
    rw [List.length_cons,ih t]

theorem scaleError (m : ys∈draws xs n) (w : X → Int) :
    add ys (center xs w)=(xs.length:Int)*add ys w-n*add xs w := by
  unfold center
  rw [addSub,multiply,constant,sizeOfDraw m]

theorem squareOrder {a b : Int} (p : 0≤a) (e : a≤b) : a*a≤b*b :=
  Int.le_trans (Int.mul_le_mul_of_nonneg_right e p)
    (Int.mul_le_mul_of_nonneg_left e (Int.le_trans p e))

theorem tail (m : ys∈draws xs n) (p : 0<n) (u : 0≤add xs w) :
    ((n:Int)*add xs w)*((n:Int)*add xs w)*
      error (quarter (add xs w)) (sample xs.length n w ys) ≤
    16*(add ys (center xs w)*add ys (center xs w)) := by
  let s := add ys (center xs w)
  have j : 0≤s*s := by
    by_cases b : 0≤s
    · exact Int.mul_nonneg b b
    exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  have a : 0≤(n:Int)*add xs w := Int.mul_nonneg (by omega) u
  have e : s=(xs.length:Int)*add ys w-n*add xs w := scaleError m w
  unfold error
  split
  · change _≤16*(s*s);omega
  rename_i h
  simp only [quarter,sample,Int.mul_one] at h ⊢
  have r : (n:Int)*add xs w≤4*s ∨ (n:Int)*add xs w≤ -4*s := by
    rw [Int.mul_comm (n:Int) (add xs w)] at e ⊢
    grind
  change _≤16*(s*s)
  rcases r with t|t <;> have := squareOrder a t <;> grind

#print axioms tail
end Mean
end Marginal
end Occupancy
