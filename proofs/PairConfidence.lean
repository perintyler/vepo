import PairFair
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

def solves (xs ys : List X) (a c : Y → Prop) (n : Nat) (r d : Int) :=
  ∃ (Z : Type) (seeds : List Z) (f : List X → Z → Y), 0<seeds.length ∧
    d*failures xs n seeds f a≤r*volume xs seeds n ∧
    d*failures ys n seeds f c≤r*volume ys seeds n

theorem fixedPair (e : ys.length=zs.length)
    (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y) (v : ∀ x∈zs, tag x=some z)
    (o : ∀ w, a w → c w → False) (p : a y) (q : c z) (m : 0<d) :
    solves (xs++ys) (xs++zs) a c n r d ↔
      d*(xs.length:Int)^n≤2*r*((xs++ys).length:Int)^n := by
  have k : (xs++zs).length=(xs++ys).length := by simp [e]
  constructor
  · rintro ⟨_,s,f,l,i,j⟩
    have g := coupling xs ys zs n s f _ _ o
    unfold volume at i j
    rw [k] at j
    have := Int.mul_le_mul_of_nonneg_left g (Int.le_of_lt m)
    apply Int.le_of_mul_le_mul_left (a:=(s.length:Int)) _ (by omega)
    grind
  intro i
  have f := failFair (b:=y) (c:=z) h u p
    (by simp [error,p,show ¬a z from fun t => o _ t q]) n
  have g := failFair (b:=y) (c:=z) h v q
    (by simp [error,q,show ¬c y from fun t => o _ p t]) n
  refine ⟨_,[y,z],fallback tag,by simp,?_⟩
  simp only [volume,k,g,f,show (([y,z].length):Int)=2 by rfl]
  grind

#print axioms fixedPair
end Sharp

end Stop
end Marginal
end Occupancy
