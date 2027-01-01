import BoxBudget
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {bD : Bool} {V : Winners.Table}
variable {A C : Winners.Table}
open Planner
variable {f g : Nat → Word} {m : Nat}

theorem leastBudget (a : Box (visible ids) (arcs f) B) (b : Box (visible ids) (arcs g) B)
    (u : Mode bD (arcs f)) (v : Mode bD (arcs g)) (e : minimum ids B bD f g=some m) :
    Budget ids B bD f g m ∧ ∀ k, Budget ids B bD f g k → m≤k := by
  unfold minimum at e
  split at e
  · obtain ⟨t,i,l,r,w⟩ := List.find?_eq_some_iff_getElem.mp e
    simp only [List.getElem_range] at r w
    refine ⟨(budgetLaw a b u v).mp t,fun k s => Nat.le_of_not_gt ?_⟩
    intro z
    have := w k (by omega)
    simp [(budgetLaw a b u v).mpr s] at this
  contradiction

theorem exact (a : Box (visible ids) (arcs f) B) (b : Box (visible ids) (arcs g) B)
    (u : Mode bD (arcs f)) (v : Mode bD (arcs g)) :
    minimum ids B bD f g=some m ↔
      Budget ids B bD f g m ∧ ∀ k, Budget ids B bD f g k → m≤k := by
  refine ⟨leastBudget a b u v,?_⟩
  rintro ⟨t,s⟩
  cases z : minimum ids B bD f g with
  | none => exact False.elim ((failure a b u v).mp z ⟨m,t⟩)
  | some l =>
    obtain ⟨p,q⟩ := leastBudget a b u v z
    exact congrArg some (Nat.le_antisymm (q m t) (s l p))

theorem unbounded (a : Box (visible ids) (arcs f) B) (b : Box (visible ids) (arcs g) B)
    (u : Mode bD (arcs f)) (v : Mode bD (arcs g)) :
    minimum ids B bD f g=none ↔ ¬Chain (visible ids) (arcs f) (arcs g) := by
  rw [failure a b u v]
  apply not_congr
  refine ⟨fun ⟨_,t⟩ => forget (rowsOfEdges t),?_⟩
  intro h
  exact ⟨_,ceiling a b u v ((Planner.verified a b).mpr ((edgeLaw a b).mpr (sameMarks h)))⟩

theorem budgetRows : Budget ids B bD f g k ↔
    Track (visible ids) (B+k) (Mode bD) (arcs f) (arcs g) :=
  (serialize (fun A C i o u v D g e => closedDAG A C i o (u e) (v e) D g)).symm

#print axioms exact
#print axioms unbounded
#print axioms budgetRows
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
