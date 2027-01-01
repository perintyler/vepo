import PolicyComplete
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

theorem dominate (a : adequate is accept choices) (base : Y) (q : 0≤g)
    (t : List X → Y) :
    ∃ u∈policies is obs n base choices,
      ∀ i∈is, pay obs accept n f g i t≤pay obs accept n f g i u := by
  obtain ⟨u,m,h⟩ := cover a base (domain is obs n).eraseDups t
  refine ⟨u,m,?_⟩
  intro i l
  unfold pay
  apply Int.sub_le_sub_left
  apply Int.mul_le_mul_of_nonneg_left _ q
  apply weaker
  intro x k
  have := h x (List.mem_eraseDups.mpr (observed l k)) i l
  unfold error
  split <;> split <;> first | decide | exact False.elim (by grind)

theorem minimax (a : adequate is accept choices) (base : Y) (q : 0≤g) :
    fits is obs accept n f g ↔
    ∀ prior, prior⊆is → ∃ t, 0≤add prior (fun i => pay obs accept n f g i t) := by
  rw [← complete a base q,yes,againstAll]
  constructor
  · intro h l m
    obtain ⟨t,_,b⟩ := h l m
    exact ⟨t,b⟩
  intro h l m
  obtain ⟨t,b⟩ := h l m
  obtain ⟨u,k,c⟩ := dominate (obs:=obs) (n:=n) (f:=f) a base q t
  exact ⟨u,k,Int.le_trans b (weaker (fun i r => c i (m r)))⟩

#print axioms minimax
end Tables
end Many

end Stop
end Marginal
end Occupancy
