import TripleReports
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

def decode (z : Record Nat) : Option Case :=
  if z.2.1<40 then none
  else if (z.1<14 ↔ z.2.1<50) then
    if z.2.2%2=0 then some small else some large
  else some middle

theorem readable (i : Case) :
    (records i).all (fun z => decode z==some i)=true := by
  cases i <;> decide

theorem known (is : List Case) :
    reveals (report common) records is acceptCase (fun z => (decode z).map output) := by
  constructor
  · intro x m
    obtain ⟨p,u,rfl⟩ := List.mem_map.mp m
    obtain ⟨z,j⟩ := p
    have t := (List.mem_zipIdx u).2.1
    rw [show common.length=40 by rfl] at t
    simp only [decode,ite_eq_left (show j<40 by omega),Option.map_none]
  intro i _
  refine ⟨output i,accepted i,?_⟩
  intro x m
  have := eq_of_beq (List.all_eq_true.mp (readable i) x m)
  change (decode x).map output=_
  rw [this]
  rfl

#print axioms readable
#print axioms known
end Triple
end Many

end Stop
end Marginal
end Occupancy
