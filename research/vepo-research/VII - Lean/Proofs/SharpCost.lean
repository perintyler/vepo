import SharpHits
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

theorem seekCost (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y)
    (p : seek tag l=none) (n : Nat) :
    (ys.length:Int)*cost (xs++ys) n (seek tag) l=
      (xs++ys).length*(((xs++ys).length:Int)^n-(xs.length:Int)^n) := by
  induction n generalizing l with
  | zero => simp [cost,draws,run,add]
  | succ n ih =>
    rw [(ask _ _ (fun _ => True) p).2,appendSum,Int.mul_add,Int.mul_add,← Mean.multiply]
    have a := addExt
      (f:=fun x => (ys.length:Int)*cost (xs++ys) n (seek tag) (x::l))
      (g:=fun _ => (xs++ys).length*(((xs++ys).length:Int)^n-(xs.length:Int)^n))
      (xs:=xs) (fun x m => ih (l:=x::l) (h x m))
    have b := addExt
      (f:=fun x => cost (xs++ys) n (seek tag) (x::l))
      (g:=fun _ => 0)
      (xs:=ys) (by
        intro x m
        have t : seek tag (x::l)=some y := u x m
        exact (halt _ _ (fun _ => True) t).2)
    rw [a,b,constant,constant,Int.pow_succ,Int.pow_succ,List.length_append,Int.natCast_add]
    grind

#print axioms seekCost
end Sharp

end Stop
end Marginal
end Occupancy
