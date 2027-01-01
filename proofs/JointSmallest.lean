import JointMinimum
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

omit [DecidableEq X] in
theorem decode (default : C) (h : refines is obs key code) :
    ∃ f : K → C, ∀ x, used is obs x → f (key x)=code x := by
  let ok := fun k => ∃ x, used is obs x ∧ key x=k
  refine ⟨fun k => if a : ok k then code a.choose else default,?_⟩
  intro x p
  have a : ok (key x) := ⟨x,p,rfl⟩
  simp only [dite_eq_left a]
  exact h _ a.choose_spec.1 _ p a.choose_spec.2

omit [DecidableEq X] in
theorem length (h : refines is obs key code) {xs : List X} (p : ∀ x∈xs, used is obs x) :
    (Cache.pack code xs).length≤(Cache.pack key xs).length := by
  cases xs with
  | nil => exact Nat.le_refl _
  | cons x xs =>
    let src : Cache.Cap X := ⟨0,0,fun _ => 0⟩
    let dst : Cache.Cap C := ⟨0,0,fun _ => 0⟩
    obtain ⟨f,r⟩ := decode (code x) h
    have d := (Cache.compressed (src:=src) (dst:=dst) (f:=code)
      (fun _ => Nat.le_refl _) (x::xs)).1
    rw [← List.length_map (f:=f)]
    apply List.Nodup.length_le_of_subset d
    intro y m
    obtain ⟨a,k,rfl⟩ := Cache.mem.mp m
    exact List.mem_map.mpr ⟨_,Cache.mem.mpr ⟨a,k,rfl⟩,r a (p a k)⟩

theorem smallest (h : refines is obs key code) (p : universal is obs key)
    {xs : List X} (q : ∀ x∈xs, used is obs x) :
    (Cache.pack (joint is obs code) xs).length≤(Cache.pack key xs).length :=
  length (minimum.mpr ⟨h,p⟩) q

#print axioms smallest
end Combined
end Posterior
end Occupancy
