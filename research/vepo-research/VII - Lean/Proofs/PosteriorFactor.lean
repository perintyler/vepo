import PosteriorScale
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable [DecidableEq X] {i j : I} {x y : X}

theorem factorLaw : factors is obs key ↔ proportional is obs key := by
  refine ⟨columns,?_⟩
  intro p
  let pool := is.flatMap obs
  let d := denominator pool
  let seen := fun k => ∃ x∈pool, key x=k
  let w := fun i k => if h : seen k then
    d/pool.count h.choose * (obs i).count h.choose else 0
  have eq (i) (m : i∈is) (x) (r : x∈pool) : d*(obs i).count x=pool.count x*w i (key x) := by
    have h : seen (key x) := ⟨x,r,rfl⟩
    simp only [w,dite_eq_left h]
    exact rescale (cross p m h.choose_spec.2.symm) (divisor h.choose_spec.1)
  refine ⟨d,pool,fun i k => w i k,by have h : 0<d := denomPos pool;omega,?_⟩
  intro i m F
  have u : pool⊆keys is obs := fun _ h => (member _ _).mpr h
  rw [over (Seed.unique _ _) (covers m obs),← Mean.multiply,over (Seed.unique _ _) u]
  apply addExt
  intro x r
  have h : x∈pool := (member _ _).mp r
  rw [← Int.mul_assoc,← Int.natCast_mul,eq i m x h,Int.natCast_mul,Int.mul_assoc]

#print axioms factorLaw
end Posterior
end Occupancy
