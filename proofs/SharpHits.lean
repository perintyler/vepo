import StopUpper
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

def seek (tag : X → Option Y) : List X → Option Y
  | [] => none
  | x::_ => tag x

theorem seekHits (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y)
    (v : ok y) (p : seek tag l=none) (n : Nat) :
    hits (xs++ys) n (seek tag) l ok=
      ((xs++ys).length:Int)^n-(xs.length:Int)^n := by
  induction n generalizing l with
  | zero => simp [hits,draws,run,p,delivered,add]
  | succ n ih =>
    rw [(ask _ _ ok p).1,appendSum]
    have a := addExt
      (f:=fun x => hits (xs++ys) n (seek tag) (x::l) ok)
      (g:=fun _ => ((xs++ys).length:Int)^n-(xs.length:Int)^n)
      (xs:=xs) (fun x m => ih (l:=x::l) (h x m))
    have b := addExt
      (f:=fun x => hits (xs++ys) n (seek tag) (x::l) ok)
      (g:=fun _ => ((xs++ys).length:Int)^n)
      (xs:=ys) (by
        intro x m
        have t : seek tag (x::l)=some y := u x m
        rw [(halt _ _ ok t).1,delivered,ite_eq_left v,Int.mul_one])
    rw [a,b,constant,constant,Int.pow_succ,Int.pow_succ,List.length_append,Int.natCast_add]
    grind

#print axioms seekHits
end Sharp

end Stop
end Marginal
end Occupancy
