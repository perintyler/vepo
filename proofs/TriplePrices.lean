import TripleWords
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Many
open Sharp
variable {I : Type} {is : List I} {tail : I → List X} {accept : I → Y → Prop}
variable {f g c : Int} {estimate : List X → Z → Y}

namespace Triple
open Transition

open Case

theorem prices (i : Case) (f : Nat → Int) :
    tally (words i) f=total (rows i) f := by
  rw [← tallyLaw _ 0,tally,tally,permAdd (perm i)]
  exact addExt (fun x _ => congrArg f ((perm i).count_eq x))

theorem control (i j : Case) : side 60 (words i) (words j) := by
  have a (k : Case) : Bounded (words k) 4 := by
    intro x m
    rw [(perm k).count_eq]
    exact bound _ (data k).1 _ ((perm k).mem_iff.mp m)
  have d (k : Case) : (words k).count 0=4 := by
    rw [(perm k).count_eq]
    exact front 0 4 (List.replicate 9 4 ++ counts k)
  refine ⟨size _,size _,a _,a _,d _,d _,fun x => (support i x).trans (support j x).symm,?_⟩
  let f := fun x : Nat => (x:Int)
  change tally (words i) f=tally (words j) f
  rw [prices,prices,(data i).2.2.2,(data j).2.2.2]

def target (i : Case) := value 60 240 (rows i)

theorem score (i : Case) : gain (words i) 240=target i := by
  rw [target,value,← prices]
  apply addExt
  intro x _
  have p : (words i).count x≤60 := size i ▸ List.count_le_length
  rw [weight,size]
  exact (congrArg (fun z : Int => z^240) (Int.natCast_sub p)).symm

#print axioms control
#print axioms score
end Triple
end Many

end Stop
end Marginal
end Occupancy
