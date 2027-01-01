import MarginalEvent
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

open scoped Classical

noncomputable def error (ok : Y → Prop) (y : Y) : Int := if ok y then 0 else 1
noncomputable def failures (obs : List X) (n : Nat) (seeds : List Z)
    (estimate : List X → Z → Y) (ok : Y → Prop) :=
  add seeds (fun z => add (draws obs n) (fun l => error ok (estimate l z)))

theorem coupling (common left right : List X) (n : Nat) (seeds : List Z)
    (estimate : List X → Z → Y) (ok₁ ok₂ : Y → Prop)
    (h : ∀ y, ok₁ y → ok₂ y → False) :
    (seeds.length:Int)*(common.length:Int)^n ≤
      failures (common++left) n seeds estimate ok₁ +
      failures (common++right) n seeds estimate ok₂ := by
  unfold failures
  rw [← addBoth,← constant]
  apply weaker
  intro z _
  rw [← population]
  let f := fun xs => error ok₁ (estimate xs z)
  let g := fun xs => error ok₂ (estimate xs z)
  have p : ∀ l, 0≤f l := by intro l; unfold f error;split <;> decide
  have q : ∀ l, 0≤g l := by intro l; unfold g error;split <;> decide
  apply Int.le_trans _ (Int.add_le_add (eventSum common left n p) (eventSum common right n q))
  rw [← addBoth]
  apply weaker
  intro l _
  unfold f g error
  split <;> split <;> first | decide | exact False.elim (h _ (by assumption) (by assumption))

/-- A pair (numerator, positive denominator) estimates the target in scaled units. -/
def quarter (target : Int) (y : Int × Int) :=
  0<y.2 ∧ 3*target*y.2≤4*y.1 ∧ 4*y.1≤5*target*y.2

theorem separated {a b : Int} (h : 5*a<3*b) (y : Int × Int)
    (p : quarter a y) (q : quarter b y) : False := by
  have t := Int.mul_lt_mul_of_pos_right h p.1
  exact Int.not_le.mpr t (Int.le_trans q.2.1 p.2.2)

#print axioms coupling
#print axioms separated
end Marginal
end Occupancy
