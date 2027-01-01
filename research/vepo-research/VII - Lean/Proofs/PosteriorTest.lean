import PosteriorFactor
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

variable [DecidableEq X] {i j : I} {x y : X}

def test [DecidableEq K] (is : List I) (obs : I → List X) (key : X → K) :=
  let us := is.flatMap obs
  is.all (fun i => is.all (fun j => us.all (fun x => us.all (fun y =>
    decide (key x=key y → (obs i).count x*(obs j).count y=(obs i).count y*(obs j).count x)))))

theorem testLaw [DecidableEq K] :
    test is obs key=true ↔ factors is obs key := by
  simp only [test,List.all_eq_true,decide_eq_true_eq,factorLaw]
  constructor
  · intro h i m j r x y e
    have z (a : X) (u : a∉is.flatMap obs) (b : I) (l : b∈is) :
        (obs b).count a=0 :=
      List.count_eq_zero_of_not_mem (fun v => u (List.mem_flatMap.mpr ⟨b,l,v⟩))
    by_cases a : x∈is.flatMap obs
    · by_cases b : y∈is.flatMap obs
      · exact h i m j r x a y b e
      simp [z y b i m,z y b j r]
    simp [z x a i m,z x a j r]
  exact fun h i m j r x _ y _ => h i m j r x y

#print axioms testLaw
end Posterior
end Occupancy
