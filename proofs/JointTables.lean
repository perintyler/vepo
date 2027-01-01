import JointNoTop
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

open Stop.Many.Tables

def support (is : List I) (obs : I → List X) := (is.flatMap obs).eraseDups

def options (is : List I) (obs : I → List X) :=
  tables (none : Option X) (none::(support is obs).map some) (support is obs)

theorem table (is : List I) (obs : I → List X) (key : X → K) :
    ∃ t∈options is obs, refines is obs key t ∧ refines is obs t key := by
  let xs := support is obs
  let answers := none::xs.map some
  have ok : adequate answers (fun i y => y=i) answers := by
    intro y
    by_cases m : y∈answers
    · exact ⟨y,m,fun _ _ e => e⟩
    exact ⟨none,List.mem_cons_self,fun _ u e => False.elim (m (e ▸ u))⟩
  let seen := fun k => ∃ x∈xs, key x=k
  let name := fun k => if h : seen k then some h.choose else none
  obtain ⟨t,m,h⟩ := cover ok none xs (name ∘ key)
  have e (x) (p : used is obs x) : t x=name (key x) ∧ (t x).map key=some (key x) := by
    have a : x∈xs := List.mem_eraseDups.mpr p
    have b : seen (key x) := ⟨x,a,rfl⟩
    have v : name (key x)∈answers := by
      simp only [name,dite_eq_left b]
      exact List.mem_cons_of_mem _ (List.mem_map.mpr ⟨_,b.choose_spec.1,rfl⟩)
    have r := h x a _ v rfl
    exact ⟨r,by rw [r];simp [name,b,b.choose_spec.2]⟩
  refine ⟨t,m,fun x a y b k => by rw [(e x a).1,(e y b).1,k],?_⟩
  intro x a y b k
  exact Option.some.inj ((e x a).2.symm.trans
    ((congrArg (Option.map key) k).trans (e y b).2))

#print axioms table
end Combined
end Posterior
end Occupancy
