import DoubleSplit
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

open Restore
variable {D : Nat} {other : X → Z}

namespace Double
variable {z : X} {xs : List X}

open Hall.Seed
variable [DecidableEq C]

omit [DecidableEq X] [DecidableEq C] in
theorem mapped (key : X → K) (xs : List X) :
    Cache.pack id (xs.map key)=Cache.pack key xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp only [List.map_cons,Cache.pack,ih,id_eq]

omit [DecidableEq X] [DecidableEq C] in
theorem sums (ks : List K) (f g : K → Nat) (h : ∀ k, f k≤g k) :
    (ks.map f).sum≤(ks.map g).sum := by
  induction ks with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    rw [List.map_cons,List.map_cons,List.sum_cons,List.sum_cons]
    exact Nat.add_le_add (h x) ih

theorem lower (p : allowed is obs code 2 key) :
    optimum is obs code≤(Cache.pack key (cells is obs)).length := by
  rw [splitKeys p,optimum,collectEq,mapped]
  apply sums
  intro v
  exact floorBound p (List.Pairwise.filter _ (distinct _ _)) (fun x h => (inside.mp h).1)

theorem exactPrice (is : List I) (obs : I → List X) (code : X → C) :
    (Cache.pack (paired is obs code) (cells is obs)).length=optimum is obs code := by
  apply Nat.le_antisymm _ (lower (allowedPair _ _ _))
  rw [splitKeys (allowedPair is obs code),optimum,collectEq,mapped]
  exact sums _ _ _ (fun v => ceiling v)

#print axioms lower
#print axioms exactPrice
end Double
end Combined
end Posterior
end Occupancy
