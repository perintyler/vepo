import PairWord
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

def fallback (tag : X → Option Y) (l : List X) (z : Y) :=
  (l.findSome? tag).getD z

theorem missCount (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y)
    (v : ok y) (z : Y) (n : Nat) :
    add (draws (xs++ys) n) (fun l => error ok (fallback tag l z))=
      (xs.length:Int)^n*error ok z := by
  induction n with
  | zero => simp [draws,add,fallback]
  | succ n ih =>
    rw [factor,appendSum]
    let f := fun x => add (draws (xs++ys) n) (fun l => error ok (fallback tag (x::l) z))
    have a : add xs f=add xs (fun _ => (xs.length:Int)^n*error ok z) := by
      apply addExt
      intro x w
      simpa only [f,fallback,List.findSome?_cons,h x w] using ih
    have b : add ys f=add ys (fun _ => 0) := by
      apply addExt
      intro x w
      simp [f,fallback,List.findSome?_cons,u x w,error,v,constant]
    change add xs f+add ys f=_
    rw [a,b,constant,constant,Int.pow_succ]
    grind

theorem failFair (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y)
    (v : ok y) {b c : Y} (e : error ok b + error ok c=1) (n : Nat) :
    failures (xs++ys) n [b,c] (fallback tag) ok=(xs.length:Int)^n := by
  unfold failures
  rw [add,add,add,missCount h u v,missCount h u v,Int.add_zero,← Int.mul_add,e,Int.mul_one]

#print axioms failFair
end Sharp

end Stop
end Marginal
end Occupancy
