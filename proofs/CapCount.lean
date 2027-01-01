import CapBlock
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

theorem blockCount (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y) (v : ok y)
    {j k : Y} (p : error ok j+error ok k=1) (a b n : Nat) :
    let s := (xs.length:Int)^n
    let t := ((xs++ys).length:Int)^n
    let zs := block j k a b
    let os := xs++ys
    volume os zs n=2*(a+(b:Int))*t ∧
      volume os zs n-wins os zs (play tag n) ok n=a*t+b*s ∧
      (ys.length:Int)*work os zs (play tag n) n=2*b*(os.length:Int)*(t-s) := by
  intro s t zs os
  have r (z : Y) : delivered ok (some z)=1-error ok z := by
    rw [delivered];unfold error;split <;> decide
  have w (z : Y) := halt (P:=fun _ => some z) (l:=[]) (y:=z) os n ok rfl
  have l : volume os zs n=2*(a+(b:Int))*t := by
    simp only [volume,zs,block,List.length_append,List.length_replicate,Int.natCast_add,t,os]
    grind
  refine ⟨l,?_,?_⟩
  · rw [l,wins,weighted]
    simp only [play,(w _).1,r,(capped h u v _ n).1,os,t,s]
    grind
  rw [work,weighted]
  simp only [play,(w _).2,os,(capped h u v _ n).2,Int.zero_add,Int.mul_zero]
  have := congrArg (fun x : Int => (b:Int)*x) (seekCost (l:=[]) h u rfl n)
  unfold t s
  grind

#print axioms blockCount
end Cap
end Sharp

end Stop
end Marginal
end Occupancy
