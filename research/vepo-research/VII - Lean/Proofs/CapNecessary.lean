import CapAttain
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Sharp
variable {tag : X → Option Y} {y z : Y}

namespace Cap
variable {f g : Int}

def accepts (ok : Y → Prop) (o : Option Y) := ∃ y, o=some y ∧ ok y

def simulate (π : Plan X Y Z) (l : List X) (z : Z) := (run (π z) [] l).1

theorem misses (xs : List X) (seeds : List Z) (π : Plan X Y Z) (ok : Y → Prop) (n : Nat) :
    failures xs n seeds (simulate π) (accepts ok)=volume xs seeds n-wins xs seeds π ok n := by
  have e (y : Option Y) : error (accepts ok) y=1-delivered ok y := by
    cases y with
    | none => simp [error,accepts,delivered]
    | some y => by_cases h : ok y <;> simp [error,accepts,delivered,h]
  simp only [failures,e,simulate,addSub,constant,Mean.count,Int.mul_one,wins,hits,volume]

theorem budgetLower {t z u w a b : Int} (l : 0<t) (p : 0<z) (v : 0≤u)
    (m : 0<d) (q : 0<g)
    (i : g*(z-a)≤f*z) (j : g*(z-b)≤f*z)
    (x : t*(a+b-z)≤u*w) (y : d*w≤r*z) :
    d*(g-2*f)*t≤g*u*r := by
  have := Int.mul_le_mul_of_nonneg_left (Int.add_le_add i j) (Int.le_of_lt (Int.mul_pos m l))
  have := Int.mul_le_mul_of_nonneg_left x (Int.le_of_lt (Int.mul_pos m q))
  have := Int.mul_le_mul_of_nonneg_left y (Int.mul_nonneg (Int.le_of_lt q) v)
  apply Int.le_of_mul_le_mul_right _ p
  grind

#print axioms budgetLower
end Cap
end Sharp

end Stop
end Marginal
end Occupancy
