import PolicyScore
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

namespace Tables
open Game
variable {choices : List Y} {obs : I → List X}

variable [DecidableEq X]

def policies (is : List I) (obs : I → List X) (n : Nat) (base : Y) (choices : List Y) :=
  tables base choices (domain is obs n).eraseDups

theorem represent (a : adequate is accept choices) (base : Y) (q : 0≤g)
    (p : fits is obs accept n f g) :
    mixed is (policies is obs n base choices) (pay obs accept n f g) := by
  obtain ⟨Z,s,u,b,j⟩ := p
  have C (z : Z) := cover a base (domain is obs n).eraseDups (fun l => u l z)
  let t := fun z => Classical.choose (C z)
  have h (z : Z) := Classical.choose_spec (C z)
  refine ⟨s.map t,?_,by simpa,?_⟩
  · intro k m
    obtain ⟨z,_,rfl⟩ := List.mem_map.mp m
    exact (h z).1
  intro i m
  have l := preserve (obs:=obs) (n:=n) (accept:=accept) (estimate:=u) (seeds:=s) (t:=t) (i:=i)
    (fun z w b => (h z).2 _ (List.mem_eraseDups.mpr (observed m b)) i m)
  have y := Int.le_trans (Int.mul_le_mul_of_nonneg_left l q) (j i m)
  rw [score,volume,List.length_map]
  unfold volume at y
  omega

theorem complete (a : adequate is accept choices) (base : Y) (q : 0≤g) :
    decideGame is (policies is obs n base choices) (pay obs accept n f g)=true ↔
    fits is obs accept n f g := by
  rw [yes]
  exact ⟨works,represent a base q⟩

#print axioms complete
end Tables
end Many

end Stop
end Marginal
end Occupancy
