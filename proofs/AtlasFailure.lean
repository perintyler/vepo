import GreedyCube
namespace Atlas
variable {n : Nat}

namespace Failure

def legal (x : Point 3) : Nat :=
  if x 0 then (if x 1 && x 2 then 0 else 1)
  else if x 1 || x 2 then 0 else 1
def used (x : Point 3) : Nat :=
  if x 0 then (if x 1 then 0 else 1)
  else if x 1 || x 2 then 0 else 1

theorem misleading :
    Clean legal used ∧ total used<total legal ∧
    total (branch false used)<total (branch true used) ∧
    Covered (branch false legal) (branch false used) ∧
    choose legal used=put true (put true (put false unit)) := by
  refine ⟨?_,by decide +kernel,by decide +kernel,?_,rfl⟩
  · intro x
    unfold legal used
    cases x 0 <;> cases x 1 <;> cases x 2 <;> decide
  · exact fun _ => Nat.le_refl _

def pair (a b : Option Bool) : Cube 2 := Fin.cases a (fun _ => b)
def both := [pair (some false) none,pair none (some false)]

theorem overlap : mass both=2^2 ∧ ¬Covered (ones 2) (tally both) := by
  refine ⟨rfl,fun h => ?_⟩
  have p := h (fun _ => true)
  exact (by decide : ¬1≤0) p

#print axioms misleading
#print axioms overlap
end Failure
end Atlas
