import PolicyTables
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

noncomputable def pay (obs : I → List X) (accept : I → Y → Prop) (n : Nat)
    (f g : Int) (i : I) (t : List X → Y) :=
  f*((obs i).length:Int)^n-g*add (draws (obs i) n) (fun l => error (accept i) (t l))

theorem score (obs : I → List X) (accept : I → Y → Prop) (n : Nat)
    (f g : Int) (i : I) (s : List (List X → Y)) :
    add s (pay obs accept n f g i)=f*volume (obs i) s n-
      g*failures (obs i) n s (fun l t => t l) (accept i) := by
  unfold pay volume failures
  rw [addSub,constant,Mean.multiply]
  grind

theorem works {cols : List (List X → Y)}
    (h : mixed is cols (pay obs accept n f g)) : fits is obs accept n f g := by
  obtain ⟨l,_,p,v⟩ := h
  refine ⟨_,l,fun l t => t l,p,?_⟩
  intro i m
  have a := v i m
  rw [score] at a
  omega

theorem preserve {t : Z → List X → Y} {i : I}
    (h : ∀ z, ∀ l∈draws (obs i) n, accept i (estimate l z) → accept i (t z l)) :
    failures (obs i) n (seeds.map t) (fun l a => a l) (accept i)≤
    failures (obs i) n seeds estimate (accept i) := by
  rw [failures,failures,Transition.mapAdd]
  apply weaker
  intro z _
  apply weaker
  intro l m
  have := h z l m
  unfold error
  split <;> split <;> first | decide | contradiction | exact False.elim (by grind)

#print axioms works
#print axioms preserve
end Tables
end Many

end Stop
end Marginal
end Occupancy
