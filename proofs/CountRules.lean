import Std
namespace Counts
variable {α : Type} {x : α} {xs : List α} {ys : List Nat}

/-- Coordinates are named. Repeated names denote distinct variables with the
    same column. Missing entries in an assignment act as zero. -/
def dot (f : α → Int) : List α → List Nat → Int
  | [], _ => 0
  | _::_, [] => 0
  | x::xs, y::ys => f x * y + dot f xs ys

structure Rule (α : Type) where
  coeff : α → Int
  demand : Nat

abbrev System (α : Type) := List (Rule α)

def Holds (xs : List α) (ys : List Nat) (p : Rule α) :=
  (p.demand : Int) ≤ dot p.coeff xs ys

def Solves (xs : List α) (ys : List Nat) (ps : System α) :=
  ∀ p ∈ ps, Holds xs ys p

def scale (d : Nat) (ys : List Nat) := ys.map (d * ·)

theorem scaled (f : α → Int) (d : Nat) (xs : List α) (ys : List Nat) :
    dot f xs (scale d ys) = (d : Int) * dot f xs ys := by
  induction xs generalizing ys with
  | nil => simp [dot]
  | cons x xs ih =>
    cases ys with
    | nil => simp [scale,dot]
    | cons y ys =>
      change f x * ((d*y : Nat) : Int) + dot f xs (scale d ys) = _
      rw [ih,Int.natCast_mul,dot]
      grind

def blend (p q : Rule α) (a b : Nat) : Rule α where
  coeff z := (a : Int)*p.coeff z + (b : Int)*q.coeff z
  demand := a*p.demand+b*q.demand

theorem linear (p q : Rule α) (a b : Nat) (xs : List α) (ys : List Nat) :
    dot (blend p q a b).coeff xs ys =
      (a : Int)*dot p.coeff xs ys + (b : Int)*dot q.coeff xs ys := by
  induction xs generalizing ys with
  | nil => simp [dot]
  | cons x xs ih =>
    cases ys with
    | nil => simp [dot]
    | cons y ys =>
      rw [dot,ih,dot,dot]
      simp only [blend]
      grind

def deficit (xs : List α) (ys : List Nat) (p : Rule α) : Int :=
  (p.demand : Int) - dot p.coeff xs ys

theorem headLaw (p : Rule α) (y : Nat) :
    Holds (x::xs) (y::ys) p ↔ deficit xs ys p ≤ p.coeff x * y := by
  unfold Holds deficit
  rw [dot]
  omega

#print axioms scaled
#print axioms linear
end Counts
