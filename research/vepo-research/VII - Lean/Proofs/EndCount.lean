import EndCorner
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

noncomputable def hits (xs : List X) (p : X → Prop) : Int :=
  ((xs.filter (fun x => decide (p x))).length : Int)

theorem step (x : X) (xs : List X) (p : X → Prop) :
    hits (x::xs) p=hits xs p+if p x then 1 else 0 := by
  by_cases h : p x <;> simp [hits,h]

noncomputable def change (R : X → Nat → Nat → Prop) (xs : List X) (a b : Nat) :=
  hits xs (Feasible R a (b+1))+hits xs (Feasible R (a+1) b)-
  hits xs (Feasible R (a+1) (b+1))-hits xs (Feasible R a b)

theorem identity (R : X → Nat → Nat → Prop) (xs : List X) (a b : Nat) :
    change R xs a b=hits xs (Cross R a b)-hits xs (fun x => Point R x (a+1) (b+1)) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    have u (h : Feasible R a b x) :=
      And.intro (relax h (Nat.le_refl _) (Nat.le_succ b))
        (relax h (Nat.le_succ a) (Nat.le_refl _))
    have l (h : Feasible R a (b+1) x) := relax h (Nat.le_succ a) (Nat.le_refl _)
    have r (h : Feasible R (a+1) b x) := relax h (Nat.le_refl _) (Nat.le_succ b)
    unfold change at *
    simp only [step]
    simp only [Cross,corner] at ih ⊢
    grind

#print axioms identity
end EndTrim
