import StopCost
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

abbrev Estimator (X Z : Type) := Plan (Record X) (Int × Int) Z

variable [DecidableEq X] {sample : Estimator X Z}

def success (xs : List X) (b : Nat) (seeds : List Z) (sample : Estimator X Z) :=
  eventual (report xs) seeds sample (quarter (gain xs b))

def budget (xs : List X) (seeds : List Z) (sample : Estimator X Z) (r d : Int) :=
  within (report xs) seeds sample r d

theorem stoppedPair (i : ∀ x∈xs, x∉ys) (j : ∀ x∈xs, x∉zs)
    (e : ys.length=zs.length) (p : 0<(xs++ys).length)
    (h : 5*gain (xs++ys) b<3*gain (xs++zs) b)
    (l : 0<seeds.length) (u : success (xs++ys) b seeds sample)
    (v : success (xs++zs) b seeds sample) (m : 0<d)
    (w : budget (xs++ys) seeds sample r d ∨ budget (xs++zs) seeds sample r d) :
    ((xs++ys).length:Int)*d≤3*ys.length*r := by
  obtain ⟨us,a,f⟩ := splitReport i
  obtain ⟨vs,c,g⟩ := splitReport j
  unfold success at u v
  unfold budget at w
  rw [a] at u w
  rw [c] at v w
  have t : (report xs++us).length=(xs++ys).length := by rw [← a,reportLength]
  have s := eitherSide (f.trans (e.trans g.symm)) (by rw [t];exact p)
    l (separated h) u v m w
  rwa [t,f] at s

#print axioms stoppedPair
end Stop
end Marginal
end Occupancy
