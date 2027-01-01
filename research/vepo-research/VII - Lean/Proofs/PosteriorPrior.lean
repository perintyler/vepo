import PosteriorSupport
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

open Tables

theorem paySum (obs : I → List X) (accept : I → Y → Prop) (n : Nat)
    (f g : Int) (js : List I) (t : List X → Y) :
    add js (fun i => pay obs accept n f g i t)=
      add js (fun i => f*((obs i).length:Int)^n)-
        g*risk (Powers.words obs n) js (fun i => error (accept i)) t := by
  unfold risk pay Powers.words
  simp only [addSub,Mean.multiply]

variable [DecidableEq X]

theorem byKey {stat : List X → K} (p : factors is (Powers.words obs n) stat)
    (a : adequate is accept choices) (base : Y) (q : 0≤g) :
    fits is obs accept n f g ↔
    ∀ prior, prior⊆is → ∃ u : K → Y,
      0≤add prior (fun i => pay obs accept n f g i (u ∘ stat)) := by
  rw [minimax a base q]
  constructor
  · intro h js m
    obtain ⟨t,w⟩ := h js m
    obtain ⟨u,k⟩ := reduce p m (fun i => error (accept i)) base t
    refine ⟨u,Int.le_trans w ?_⟩
    rw [paySum,paySum]
    exact Int.sub_le_sub_left (Int.mul_le_mul_of_nonneg_left k q) _
  intro h js m
  obtain ⟨u,w⟩ := h js m
  exact ⟨_,w⟩

theorem priorLaw (p : admits is obs) (a : adequate is accept choices)
    (base : Y) (n : Nat) (q : 0≤g) :
    fits is obs accept n f g ↔
    ∀ prior, prior⊆is → ∃ u : List I → Y,
      0≤add prior (fun i => pay obs accept n f g i
        (u ∘ pattern is (Powers.words obs n))) :=
  byKey (common p n) a base q

#print axioms priorLaw
end Posterior
end Occupancy
