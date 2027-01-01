import JointIsolate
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

variable {s : List X} [DecidableEq C]

def blocks (is : List I) (obs : I → List X) (code : X → C) (D : Nat) :=
  (Hall.subsets (support is obs)).filter (fun s =>
    compares is obs (merge s) code && feasible is obs (merge s) D)

theorem listed (q : 0<D) :
    s∈blocks is obs code D ↔
      s∈Hall.subsets (support is obs) ∧ allowed is obs code D (merge s) := by
  rw [blocks,List.mem_filter,Bool.and_eq_true,comparesLaw,feasibleLaw q]
  rfl

theorem live (h : s∈blocks is obs code D) (m : x∈s) : used is obs x :=
  List.mem_eraseDups.mp ((Hall.inclusion (List.mem_filter.mp h).1).subset m)

theorem edge (q : 0<D) (a : used is obs x) (b : used is obs y) :
    (∃ (K : Type) (k : X → K), allowed is obs code D k ∧ k x=k y) ↔
    ∃ s∈blocks is obs code D, x∈s ∧ y∈s := by
  constructor
  · rintro ⟨K,k,h,e⟩
    let s := (support is obs).filter (fun z => decide (k z=k x))
    have p (z) (m : used is obs z) : z∈s ↔ k z=k x := by
      simp [s,support,show z∈is.flatMap obs from m]
    refine ⟨s,(listed q).mpr ⟨?_,isolate q h p⟩,(p x a).mpr rfl,(p y b).mpr e.symm⟩
    exact Hall.realized (support is obs) (fun z => k z=k x)
  rintro ⟨s,h,m,n⟩
  exact ⟨_,_,((listed q).mp h).2,mergeEq.mpr (Or.inr ⟨m,n⟩)⟩

def constantOn (ss : List (List X)) (key : X → K) :=
  ∀ s∈ss, ∀ x∈s, ∀ y∈s, key x=key y

theorem topBlocks (q : 0<D) :
    top is obs code D key ↔ constantOn (blocks is obs code D) key := by
  constructor
  · intro h s m x a y b
    exact h _ _ ((listed q).mp m).2 x (live m a) y (live m b) (mergeEq.mpr (Or.inr ⟨a,b⟩))
  intro h Z k p x a y b e
  obtain ⟨s,m,u,v⟩ := (edge q a b).mp ⟨Z,k,p,e⟩
  exact h s m x u y v

#print axioms edge
#print axioms topBlocks
end Combined
end Posterior
end Occupancy
