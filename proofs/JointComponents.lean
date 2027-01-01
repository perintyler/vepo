import JointGlue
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

variable {s us : List X} {ss : List (List X)}

def label (tab : List (X × X)) (x : X) := (tab.lookup x).getD x
def record (us : List X) (g : X → X) := us.map (fun x => (x,g x))

theorem stored (p : x∈us) (g : X → X) : label (record us g) x=g x := by
  have e : (record us g).lookup x=some (g x) := by
    induction us with
    | nil => contradiction
    | cons y us ih =>
      rw [record,List.map_cons,List.lookup_cons]
      by_cases h : x=y
      · simp [h]
      rw [show (x==y)=false by simpa using h]
      exact ih ((List.mem_cons.mp p).resolve_left h)
  simp [label,e]

def components (us : List X) : List (List X) → List (X × X)
  | [] => []
  | s::ss =>
    let t := components us ss
    record us (glue (label t) s)

theorem united (p : ∀ x, used is obs x → x∈us)
    (q : ∀ s∈ss, ∀ x∈s, used is obs x) :
    constantOn ss (label (components us ss)) := by
  induction ss with
  | nil => simp [constantOn]
  | cons s ss ih =>
    let g := label (components us ss)
    have r : ∀ t∈ss, ∀ x∈t, used is obs x :=
      fun t m => q t (List.mem_cons_of_mem s m)
    have z : constantOn ss (glue g s) := supported r (ih r) (mono _ _)
    intro t m x a y b
    rw [components,stored (p x (q t m x a)),stored (p y (q t m y b))]
    rcases List.mem_cons.mp m with rfl|u
    · exact bonded _ a b
    exact z t u x a y b

theorem finest (p : ∀ x, used is obs x → x∈us)
    (q : ∀ s∈ss, ∀ x∈s, used is obs x) (h : constantOn ss key) :
    refines is obs (label (components us ss)) key := by
  induction ss with
  | nil =>
    intro x _ y _ e
    have : x=y := e
    rw [this]
  | cons s ss ih =>
    have r : ∀ t∈ss, ∀ x∈t, used is obs x :=
      fun t m => q t (List.mem_cons_of_mem s m)
    have v := ih r (fun t m => h t (List.mem_cons_of_mem s m))
    intro x a y b e
    rw [components,stored (p x a),stored (p y b)] at e
    exact glueLeast _ (q s List.mem_cons_self) v (h s List.mem_cons_self) x a y b e

#print axioms united
#print axioms finest
end Combined
end Posterior
end Occupancy
