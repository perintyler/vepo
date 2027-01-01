import ManyExact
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

inductive Case where
  | small | middle | large
  deriving DecidableEq, Repr

open Case

def counts : Case → List Nat
  | small => low++low
  | middle => low++high
  | large => high++high

def common := emit 0 (List.replicate 10 4)
def rows (i : Case) := List.replicate 10 4 ++ counts i
def rare (i : Case) :=
  let l := emit 10 (counts i)
  if i=middle then l.reverse else l
def words (i : Case) := common++rare i

theorem perm (i : Case) : (words i).Perm (emit 0 (rows i)) := by
  rw [rows,join,List.length_replicate]
  apply List.Perm.append_left
  simp only [rare]
  split
  · exact List.reverse_perm _
  exact List.Perm.refl _

theorem data (i : Case) :
    valid (rows i) ∧ (rows i).sum=60 ∧ (rows i).length=18 ∧
    total (rows i) (fun x => (x:Int))=216 := by
  have a : valid (rows i) := by
    intro x m
    cases i <;> simp [rows,counts,low,high] at m <;> omega
  exact ⟨a,by cases i <;> decide⟩

theorem size (i : Case) : (words i).length=60 := by
  rw [(perm i).length_eq,Transition.length,(data i).2.1]

theorem support (i : Case) (x : Nat) : x∈words i ↔ x<18 := by
  rw [(perm i).mem_iff]
  constructor
  · intro m;have := (between m).2;rw [(data i).2.2.1] at this;omega
  intro m
  exact present (data i).1 (by omega) (by rw [(data i).2.2.1];omega)

#print axioms data
#print axioms support
end Triple
end Many

end Stop
end Marginal
end Occupancy
