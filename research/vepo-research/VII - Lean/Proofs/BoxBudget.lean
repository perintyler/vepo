import BoxSolver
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

theorem enlarge (a : Box I E B) (l : B≤n) : Box I E n :=
  ⟨fun _ h => Nat.lt_of_lt_of_le (a.1 _ h) l,fun _ _ h =>
    ⟨Nat.lt_of_lt_of_le (a.2 _ _ h).1 l,Nat.lt_of_lt_of_le (a.2 _ _ h).2 l⟩⟩

def Budget (ids : Word) (B : Nat) (bD : Bool) (f g : Nat → Word) (k : Nat) :=
  Toggles (visible ids) (B+k) (Mode bD) (arcs f) (arcs g)

theorem budgetLaw (a : Box (visible ids) (arcs f) B) (b : Box (visible ids) (arcs g) B)
    (u : Mode bD (arcs f)) (v : Mode bD (arcs g)) :
    test ids (B+k) bD f g=true ↔ Budget ids B bD f g k :=
  Jump.verified (enlarge a (Nat.le_add_right _ _)) (enlarge b (Nat.le_add_right _ _)) u v

theorem requiredPlan (w : Budget ids B bD f g k)
    (a : Box (visible ids) (arcs f) B) (b : Box (visible ids) (arcs g) B) :
    Planner.check ids B f g=true :=
  (Planner.verified a b).mpr ((edgeLaw a b).mpr (sameMarks (forget (rowsOfEdges w))))

theorem ceiling (a : Box (visible ids) (arcs f) B) (b : Box (visible ids) (arcs g) B)
    (u : Mode bD (arcs f)) (v : Mode bD (arcs g)) (h : Planner.check ids B f g=true) :
    Budget ids B bD f g (B*B-B) := by
  have l : B≤B*B := by
    cases B with
    | zero => simp
    | succ n => rw [Nat.mul_succ];omega
  unfold Budget
  rw [Nat.add_sub_of_le l]
  exact transferMode (fun _ t p => t ⟨u p,v p⟩) ((Planner.verified a b).mp h)

def minimum (ids : Word) (B : Nat) (bD : Bool) (f g : Nat → Word) :=
  if Planner.check ids B f g then
    (List.range (B*B-B+1)).find? (fun k => test ids (B+k) bD f g)
  else none

theorem failure (a : Box (visible ids) (arcs f) B) (b : Box (visible ids) (arcs g) B)
    (u : Mode bD (arcs f)) (v : Mode bD (arcs g)) :
    minimum ids B bD f g=none ↔ ¬∃ k, Budget ids B bD f g k := by
  unfold minimum
  split
  · rename_i h
    have c := ceiling a b u v h
    rw [List.find?_eq_none]
    exact ⟨fun z => False.elim (z _ (List.mem_range.mpr (Nat.lt_succ_self _))
      ((budgetLaw a b u v).mpr c)),fun z => False.elim (z ⟨_,c⟩)⟩
  rename_i h
  exact ⟨fun _ ⟨_,w⟩ => h (requiredPlan w a b),fun _ => rfl⟩

#print axioms ceiling
#print axioms failure
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
