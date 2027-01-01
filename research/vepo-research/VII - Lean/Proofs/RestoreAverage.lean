import RestoreCost
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

def loose (is : List I) (obs : I → List X) (key : X → K) (D : Nat) :=
  ∃ row : K → List X, (∀ i∈is, ∀ x∈obs i, (row (key x)).length=D) ∧ exactRows is obs key D row

theorem relax (h : reconstruct is obs key D) : loose is obs key D := by
  obtain ⟨row,p,r⟩ := h
  exact ⟨row,fun i m x t => (p i m x t).1,r⟩

theorem flatten (xs : List X) (f : X → List Y) (g : Y → Int) :
    add (xs.flatMap f) g=add xs (fun x => add (f x) g) := by
  induction xs with
  | nil => rfl
  | cons x xs ih => rw [List.flatMap_cons,appendSum,ih,add]

def sampleRule (row : K → List X) (t : X → Y) (base : Y) (n : Nat) (k : K) :=
  entry base ((row k).map t) n

theorem sameLaw (d : ∀ i∈is, ∀ x∈obs i, (row (key x)).length=D)
    (h : exactRows is obs key D row) (m : i∈is) (t : X → Y) (base : Y) (g : Y → Int) :
    add (List.range D) (fun n => add (obs i) (fun x => g (sampleRule row t base n (key x))))=
    D*add (obs i) (fun x => g (t x)) := by
  rw [exchange,← (multSum (obs i) D (fun x => g (t x))).2,
    ← Sharp.permAdd (h i m),flatten]
  apply addExt
  intro x r
  unfold sampleRule
  rw [sample base ((row (key x)).map t) D (by rw [List.length_map,d i m x r]) g,Transition.mapAdd]
  rfl

#print axioms sameLaw
end Restore
end Posterior
end Occupancy
