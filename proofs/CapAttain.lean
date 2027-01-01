import CapCount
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

def meets (xs : List X) (seeds : List Z) (π : Plan X Y Z) (ok : Y → Prop)
    (n : Nat) (f g r d : Int) :=
  g*(volume xs seeds n-wins xs seeds π ok n)≤f*volume xs seeds n ∧
    d*work xs seeds π n≤r*volume xs seeds n

def joint (xs ys : List X) (a c : Y → Prop) (n : Nat) (f g r d : Int) :=
  ∃ (Z : Type) (seeds : List Z) (π : Plan X Y Z), 0<seeds.length ∧
    meets xs seeds π a n f g r d ∧ meets ys seeds π c n f g r d

theorem attain {a b : Nat} (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y)
    (v : ok y) {j k : Y} (p : error ok j+error ok k=1)
    (A : (a:Int)=2*f*((xs++ys).length:Int)^n-g*(xs.length:Int)^n)
    (B : (b:Int)=(g-2*f)*((xs++ys).length:Int)^n)
    (q : 0<g) (l : 0<ys.length)
    (e : d*(g-2*f)*(xs++ys).length≤g*ys.length*r) :
    meets (xs++ys) (block j k a b) (play tag n) ok n f g r d := by
  obtain ⟨w,s,t⟩ := blockCount h u v p a b n
  have z := Int.mul_le_mul_of_nonneg_right e
    (Int.mul_nonneg (Int.natCast_nonneg (block j k a b).length)
      (Int.pow_nonneg (Int.natCast_nonneg (xs++ys).length) (m:=n)))
  change _*volume (xs++ys) (block j k a b) n≤_*volume (xs++ys) (block j k a b) n at z
  have y0 : g*ys.length*work (xs++ys) (block j k a b) (play tag n) n=
      (g-2*f)*(xs++ys).length*volume (xs++ys) (block j k a b) n := by
    rw [Int.mul_assoc,t,w,A,B];grind
  constructor
  · rw [s,w,A,B];grind
  apply Int.le_of_mul_le_mul_left _ (Int.mul_pos q (show 0<(ys.length:Int) by omega))
  rw [Int.mul_left_comm _ d,y0]
  grind

#print axioms attain
end Cap
end Sharp

end Stop
end Marginal
end Occupancy
