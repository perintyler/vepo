import LinearLaw
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

open Planner Geometry.Fixed.Jump Duel.Data
variable {f g : Nat → Word} {ids : Word} {bD : Bool}

theorem spareBound (a : Box (visible ids) (arcs f) B) (b : Box (visible ids) (arcs g) B)
    (u : Mode bD (arcs f)) (v : Mode bD (arcs g)) (e : minimum ids B bD f g=some n) :
    n≤min (3*B) (B*B-B) := by
  obtain ⟨t,r⟩ := leastBudget a b u v e
  refine Nat.le_min.mpr ⟨r _ ?_,r _ (ceiling a b u v (requiredPlan t a b))⟩
  unfold Budget
  rw [show B+3*B=4*B by omega]
  exact transferMode (fun _ h p => h ⟨u p,v p⟩)
    ((linear a b).mpr (sameMarks (forget (rowsOfEdges t))))

#print axioms spareBound
end Linear
end Rewire
end Envelope
