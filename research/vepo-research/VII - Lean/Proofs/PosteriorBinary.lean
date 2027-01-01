import PosteriorLoss
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable [DecidableEq X] {i j : I} {x y : X}

def universal (is : List I) (obs : I → List X) (key : X → K) :=
  ∀ js, js⊆is → ∀ (Y : Type), Nonempty Y → ∀ (cost : I → Y → Int) (t : X → Y),
    ∃ u : K → Y, risk obs js cost (u ∘ key)≤risk obs js cost t

theorem binaryLaw : binary is obs key ↔ factors is obs key := by
  constructor
  · intro h
    apply factorLaw.mpr
    intro i m j r x y e
    exact Nat.le_antisymm (bound h m r e.symm) (bound h m r e)
  intro p i m j r _ a _ _ b _ _ t
  have e : [i,j]⊆is := by simp [List.cons_subset,m,r]
  exact reduce p e (loss i a b) false t

theorem universalLaw : universal is obs key ↔ binary is obs key := by
  constructor
  · intro h i m j r _ a _ _ b _ _ t
    exact h [i,j] (by simp [List.cons_subset,m,r]) Bool ⟨true⟩ (loss i a b) t
  intro h js q Y y c t
  exact reduce (binaryLaw.mp h) q c (Classical.choice y) t

theorem safeLaw : safe is obs key ↔ binary is obs key := by
  constructor
  · intro h i m j r _ a _ _ b _ _ t
    exact h i m j r (loss i a b) t
  intro h i m j r c t
  exact universalLaw.mpr h [i,j] (by simp [List.cons_subset,m,r]) Bool ⟨false⟩ c t

theorem checkRisk [DecidableEq K] : test is obs key=true ↔ universal is obs key := by
  rw [testLaw,universalLaw,binaryLaw]

#print axioms checkRisk
end Posterior
end Occupancy
