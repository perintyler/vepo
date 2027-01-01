import StopLimit
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

theorem uncapped (e : ys.length=zs.length) (p : 0<(xs++ys).length)
    (l : 0<seeds.length) (h : ∀ y, a y → c y → False)
    (u : eventual (xs++ys) seeds π a) (v : eventual (xs++zs) seeds π c)
    (m : 0<d) (w : within (xs++ys) seeds π r d) :
    ((xs++ys).length:Int)*d≤3*ys.length*r := by
  let t := ((xs++ys).length:Int)
  let j := 2*(t*d)+1
  have k : 0<t := by unfold t;omega
  have s : 0<j := by have := Int.mul_pos k m;unfold j;omega
  obtain ⟨i,f⟩ := u j s
  obtain ⟨i',g⟩ := v j s
  let n := max i i'
  have b := g n (Nat.le_max_right _ _)
  have z : volume (xs++zs) seeds n=volume (xs++ys) seeds n := by simp [volume,e]
  rw [z] at b
  have y : 0<volume (xs++ys) seeds n := Int.mul_pos (by omega) (Int.pow_pos k)
  have a' := combineCosts k (Int.natCast_nonneg ys.length) m y s
    (f n (Nat.le_max_left _ _)) b (horizon xs ys zs e h seeds π n) (w n)
  change t*d≤_
  apply Classical.byContradiction
  intro o
  have r' := Int.mul_le_mul_of_nonneg_left (show 3*ys.length*r+1≤t*d by omega)
    (Int.le_of_lt s)
  have eq : j=2*(t*d)+1 := rfl
  grind

theorem eitherSide (e : ys.length=zs.length) (p : 0<(xs++ys).length)
    (l : 0<seeds.length) (h : ∀ y, a y → c y → False)
    (u : eventual (xs++ys) seeds π a) (v : eventual (xs++zs) seeds π c)
    (m : 0<d) (w : within (xs++ys) seeds π r d ∨ within (xs++zs) seeds π r d) :
    ((xs++ys).length:Int)*d≤3*ys.length*r := by
  rcases w with j|j
  · exact uncapped e p l h u v m j
  have z : (xs++ys).length=(xs++zs).length := by simp [e]
  rw [z,e]
  exact uncapped e.symm (by omega) l (fun y q t => h y t q) v u m j

#print axioms uncapped
#print axioms eitherSide
end Stop
end Marginal
end Occupancy
