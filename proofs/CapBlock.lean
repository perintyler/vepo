import CapRule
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

theorem capped (h : ∀ x∈xs, tag x=none) (u : ∀ x∈ys, tag x=some y) (v : ok y)
    (z : Y) (n : Nat) :
    hits (xs++ys) n (untilCap tag n z) [] ok=
      ((xs++ys).length:Int)^n-(xs.length:Int)^n*error ok z ∧
    cost (xs++ys) n (untilCap tag n z) []=cost (xs++ys) n (seek tag) [] := by
  have b (l : List X) (m : l∈draws (xs++ys) n) :=
    exhausted (l:=[]) (xs:=l) (n:=n) tag z (by simp [Mean.sizeOfDraw m]) rfl
  constructor
  · rw [← population,← missCount h u v,← addSub]
    apply addExt
    intro l m
    rw [(b l m).1,delivered]
    unfold error
    split <;> decide
  exact addExt (fun l m => congrArg NatCast.natCast (b l m).2)

def play (tag : X → Option Y) (n : Nat) : Plan X Y (Bool × Y)
  | (false,z) => fun _ => some z
  | (true,z) => untilCap tag n z

def block (y z : Y) (a b : Nat) :=
  List.replicate a (false,y) ++ List.replicate a (false,z) ++
  List.replicate b (true,y) ++ List.replicate b (true,z)

theorem repeats (a : Nat) (z : Z) (g : Z → Int) :
    add (List.replicate a z) g=(a:Int)*g z := by
  induction a with
  | zero => simp [add]
  | succ a ih => rw [List.replicate_succ,add,ih,Int.natCast_succ];grind

theorem weighted (a b : Nat) (y z : Y) (g : Bool × Y → Int) :
    add (block y z a b) g=a*(g (false,y)+g (false,z))+b*(g (true,y)+g (true,z)) := by
  simp only [block,appendSum,repeats]
  grind

#print axioms capped
end Cap
end Sharp

end Stop
end Marginal
end Occupancy
