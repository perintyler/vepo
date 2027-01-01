import PosteriorRisk
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable [DecidableEq X]

def pattern (is : List I) (obs : I → List X) (x : X) :=
  is.filter (fun i => decide (x∈obs i))

theorem occurs (is : List I) (obs : I → List X) (x : X) :
    pattern is obs x∈subsets is := by
  unfold pattern
  have e := realized is (fun i => x∈obs i)
  refine Eq.mp (congrArg (fun v => v∈subsets is) (List.filter_congr ?_)) e
  intro i _
  exact congrArg (@decide (x∈obs i)) (Subsingleton.elim _ _)

theorem support {fine : I → List Z} {erase : Z → X} (p : Refines is obs fine erase) :
    factors is obs (pattern is obs) := by
  refine ⟨1,(keys is fine).map erase,(fun i l => bit (i∈l)),by decide,?_⟩
  intro i m F
  rw [Int.one_mul,← p.sum i m,restrict (p.nodup i m) m,Transition.mapAdd]
  apply addExt
  intro z a
  obtain ⟨j,b,r⟩ := List.mem_flatMap.mp ((member _ _).mp a)
  have h : i∈pattern is obs (erase z) ↔ z∈fine i := by
    rw [p.mem j b z r i m]
    simp [pattern,m]
  simp only [h,bit]
  split <;> simp

theorem common (p : admits is obs) (n : Nat) :
    factors is (Powers.words obs n) (pattern is (Powers.words obs n)) := by
  obtain ⟨_,_,_,h⟩ := p
  exact support (pulled h n)

#print axioms common
end Posterior
end Occupancy
