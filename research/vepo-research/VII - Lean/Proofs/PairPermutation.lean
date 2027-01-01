import SharpLaw
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Sharp
variable {tag : X → Option Y} {y z : Y}

theorem permAdd (e : xs.Perm ys) (f : X → Int) :
    add xs f=add ys f := by
  induction e with
  | nil => rfl
  | cons _ _ ih => simp only [add,ih]
  | swap => simp only [add];omega
  | trans _ _ h k => exact h.trans k

theorem permDraws (e : xs.Perm ys) (n : Nat) (f : List X → Int) :
    add (draws xs n) f=add (draws ys n) f := by
  induction n generalizing f with
  | zero => rfl
  | succ n ih =>
    rw [factor,factor,permAdd e]
    exact addExt (fun _ _ => ih _)

theorem permEvent (e : xs.Perm ys) :
    eventual xs seeds π ok ↔ eventual ys seeds π ok := by
  simp only [eventual,volume,wins,hits,e.length_eq,permDraws e]

theorem permBudget (e : xs.Perm ys) :
    within xs seeds π r d ↔ within ys seeds π r d := by
  simp only [within,volume,work,cost,e.length_eq,permDraws e]

theorem permFeasible {us vs : List X} (e : xs.Perm us) (h : ys.Perm vs) :
    feasible xs ys a c r d ↔ feasible us vs a c r d := by
  simp only [feasible,permEvent e,permEvent h,permBudget e,permBudget h]

#print axioms permFeasible
end Sharp

end Stop
end Marginal
end Occupancy
