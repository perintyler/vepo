import StopHorizon
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

def eventual (xs : List X) (seeds : List Z) (π : Plan X Y Z) (ok : Y → Prop) :=
  ∀ j : Int, 0<j → ∃ m : Nat, ∀ n≥m,
    (2*j-1)*volume xs seeds n≤3*j*wins xs seeds π ok n

def within (xs : List X) (seeds : List Z) (π : Plan X Y Z) (r d : Int) :=
  ∀ n, d*work xs seeds π n≤r*volume xs seeds n

theorem combineCosts {t u x y j z w : Int}
    (p : 0<t) (q : 0≤u) (l : 0<d) (v : 0<z) (m : 0<j)
    (f : (2*j-1)*z≤3*j*x) (g : (2*j-1)*z≤3*j*y)
    (e : t*(x+y-z)≤u*w) (h : d*w≤r*z) :
    t*d*(j-2)≤3*j*u*r := by
  have a := Int.mul_le_mul_of_nonneg_left (Int.add_le_add f g)
    (Int.le_of_lt (Int.mul_pos p l))
  have b := Int.mul_le_mul_of_nonneg_left e (Int.le_of_lt (Int.mul_pos l m))
  have c := Int.mul_le_mul_of_nonneg_left h (Int.mul_nonneg (Int.le_of_lt m) q)
  apply Int.le_of_mul_le_mul_right (a:=z) _ v
  grind

#print axioms combineCosts
end Stop
end Marginal
end Occupancy
