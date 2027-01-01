import PatternTally
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

open Tables Game
variable [DecidableEq X] [DecidableEq I]

def compiled (is : List I) (obs : I → List X) (t : I → Int) (n : Nat) (f g : Int)
    (i : I) (u : List I → Int × Int) :=
  f*((obs i).length:Int)^n-g*tally obs n is (obs i) (fun s => loss (t i) (u s))

def run (is : List I) (obs : I → List X) (t : I → Int) (n : Nat) (f g : Int) :=
  decideGame is (plans is (endpoint 0) (answers is t)) (compiled is obs t n f g)

theorem equal (is : List I) (obs : I → List X) (t : I → Int) (n : Nat) (f g : Int) :
    run is obs t n f g=slow is obs t n f g := by
  unfold run slow compiled
  simp only [matrix,tallyLaw,Function.comp_apply]

theorem runLaw (p : admits is obs) (t : I → Int) (n : Nat) (f : Int) (q : 0≤g) :
    run is obs t n f g=check is obs t n f g := by
  rw [equal,slowLaw p _ _ _ q]

open Sharp

theorem countedRun (is : List I) (pop : I → List X) (b n : Nat) :
    run is (fun i => counted (pop i)) (fun i => gain (pop i) b) n 1 3=true ↔
      can is pop b n := by
  have p : admits is (fun i => counted (pop i)) :=
    ⟨_,_,_,refineLabels (mult:=Prod.snd) (fun _ _ _ m => (countValue m).symm)⟩
  rw [runLaw p _ _ _ (by decide),checkLaw _ _ _ _ _ (by decide),twoThirds]
  rfl

theorem indexedRun (is : List I) (pop : I → List X) (b n : Nat) :
    run is (fun i => report (pop i)) (fun i => gain (pop i) b) n 1 3=
      Tables.indexed is pop b n := by
  have p : admits is (fun i => report (pop i)) :=
    ⟨_,_,_,refineLabels (mult:=fun _ => 1)
      (fun i _ _ m => (atMostOne (pop i) (fun x => (pop i).count x) 0 m).symm)⟩
  exact runLaw p _ _ _ (by decide)

#print axioms countedRun
#print axioms indexedRun
end Posterior
end Occupancy
