import PosteriorPrior
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

open Tables Game
variable [DecidableEq X] [DecidableEq I]

def plans (is : List I) (base : Y) (choices : List Y) :=
  tables base choices (subsets is)

noncomputable def values (is : List I) (obs : I → List X) (accept : I → Y → Prop)
    (n : Nat) (f g : Int) (i : I) (u : List I → Y) :=
  pay obs accept n f g i (u ∘ pattern is (Powers.words obs n))

theorem improve (a : adequate is accept choices) (q : 0≤g)
    (base : Y) (u : List I → Y) :
    ∃ t∈plans is base choices, ∀ i∈is,
      values is obs accept n f g i u≤values is obs accept n f g i t := by
  obtain ⟨t,m,p⟩ := cover a base (subsets is) u
  refine ⟨t,m,?_⟩
  intro i h
  apply Int.sub_le_sub_left
  apply Int.mul_le_mul_of_nonneg_left _ q
  apply weaker
  intro x _
  have := p _ (occurs is (Powers.words obs n) x) i h
  simp only [Function.comp_apply]
  unfold error
  split <;> split <;> first | decide | contradiction | exact False.elim (by grind)

theorem decision (p : admits is obs) (a : adequate is accept choices)
    (base : Y) (q : 0≤g) :
    decideGame is (plans is base choices) (values is obs accept n f g)=true ↔
      fits is obs accept n f g := by
  rw [yes,againstAll,priorLaw p a base n q]
  constructor
  · intro h l m
    obtain ⟨t,_,w⟩ := h l m
    exact ⟨t,w⟩
  intro h l m
  obtain ⟨u,w⟩ := h l m
  obtain ⟨t,r,b⟩ := improve (obs:=obs) (n:=n) (f:=f) a q base u
  exact ⟨t,r,Int.le_trans w (weaker (fun i h => b i (m h)))⟩

#print axioms decision
end Posterior
end Occupancy
