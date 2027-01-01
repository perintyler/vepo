import MarginalGain
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

theorem weaker {f g : X → Int} (l : ∀ x∈xs, f x≤g x) : add xs f≤add xs g := by
  induction xs with
  | nil => exact Int.le_refl _
  | cons x xs ih =>
    exact Int.add_le_add (l x List.mem_cons_self) (ih (fun _ m => l _ (List.mem_cons_of_mem _ m)))

theorem positive (xs : List X) {f : X → Int} (p : ∀ x, 0≤f x) : 0≤add xs f := by
  have a := weaker (xs:=xs) (f:=fun _ => 0) (g:=f) (fun x _ => p x)
  simpa [constant] using a

theorem appendSum (xs ys : List X) (f : X → Int) :
    add (xs++ys) f=add xs f+add ys f := by
  induction xs with
  | nil => simp [add]
  | cons _ _ ih => rw [List.cons_append,add,add,ih,Int.add_assoc]

theorem eventSum (xs ys : List X) (n : Nat) {f : List X → Int} (p : ∀ a, 0≤f a) :
    add (draws xs n) f≤add (draws (xs++ys) n) f := by
  induction n generalizing f with
  | zero => exact Int.le_refl _
  | succ n ih =>
    rw [factor,factor,appendSum]
    apply Int.le_trans (weaker (fun x _ => ih (f:=fun l => f (x::l)) (fun l => p _)))
    exact Int.le_add_of_nonneg_right (positive _ (fun x => positive _ (fun l => p _)))

#print axioms eventSum
end Marginal
end Occupancy
