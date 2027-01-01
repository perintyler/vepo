import JointCutTest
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

variable {s : List X} {ss : List (List X)}

def glue (g : X → X) (s : List X) (x : X) :=
  match s with
  | [] => g x
  | z::zs => if g x∈(z::zs).map g then g z else g x

omit [DecidableEq X] in
theorem supported (q : ∀ s∈ss, ∀ x∈s, used is obs x)
    (h : constantOn ss key) (p : refines is obs key other) :
    constantOn ss other :=
  fun s m x a y b => p x (q s m x a) y (q s m y b) (h s m x a y b)

theorem mono (g : X → X) (s : List X) : refines is obs g (glue g s) := by
  intro x _ y _ e
  cases s <;> simp only [glue,e]

theorem bonded (g : X → X) (m : x∈s) (r : y∈s) :
    glue g s x=glue g s y := by
  cases s with
  | nil => contradiction
  | cons z zs =>
    rw [glue,glue,ite_eq_left (List.mem_map_of_mem m),ite_eq_left (List.mem_map_of_mem r)]

theorem glueLeast (g : X → X) (q : ∀ x∈s, used is obs x)
    (p : refines is obs g key) (h : ∀ x∈s, ∀ y∈s, key x=key y) :
    refines is obs (glue g s) key := by
  cases s with
  | nil => exact p
  | cons z zs =>
    have e (x) (m : used is obs x) (a : g x∈(z::zs).map g) : key x=key z := by
      obtain ⟨y,r,u⟩ := List.mem_map.mp a
      exact (p x m y (q _ r) u.symm).trans (h y r z List.mem_cons_self)
    intro x a y b r
    simp only [glue] at r
    split at r <;> split at r
    · exact (e x a (by assumption)).trans (e y b (by assumption)).symm
    · exact (e x a (by assumption)).trans (p z (q _ List.mem_cons_self) y b r)
    · exact (p x a z (q _ List.mem_cons_self) r).trans (e y b (by assumption)).symm
    exact p x a y b r

#print axioms glueLeast
end Combined
end Posterior
end Occupancy
