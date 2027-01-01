import ExteriorSwap
namespace Exterior
variable {n d m i j k : Nat}

theorem symmetric (n) (f g : Vec) : inner n f g = inner n g f := by
  induction n generalizing f g with
  | zero => exact Int.mul_comm ..
  | succ n ih => rw [inner,inner,ih (lo f) (lo g),ih (hi f) (hi g)]

theorem innerPlus (n) (f g h : Vec) :
    inner n (plus f g) h = inner n f h + inner n g h := by
  induction n generalizing f g h with
  | zero => simp [inner,plus,Int.add_mul]
  | succ n ih => simp only [inner,loPlus,hiPlus,ih];omega

theorem innerScale (n) (a : Int) (f g : Vec) :
    inner n (scale a f) g = a * inner n f g := by
  induction n generalizing f g with
  | zero => simp [inner,scale,Int.mul_assoc]
  | succ n ih => simp only [inner,loScale,hiScale,ih];grind

theorem innerNeg (n) (f g : Vec) : inner n (neg f) g = -inner n f g := by
  induction n generalizing f g with
  | zero => simp [inner,neg,Int.neg_mul]
  | succ n ih => simp only [inner,loNeg,hiNeg,ih];omega

theorem innerZero (n) (f : Vec) : inner n zero f = 0 := by
  induction n generalizing f with
  | zero => simp [inner,zero]
  | succ n ih => simp [inner,loZero,hiZero,ih]

theorem adjoint (n) (x f g : Vec) :
    inner n (wedge n x f) g = inner n (contract n x g) f := by
  induction n generalizing x f g with
  | zero => simp [contract,wedge,innerZero]
  | succ n ih =>
    simp only [wedge,contract,inner,low,high,innerPlus,innerScale,innerNeg,ih]
    rw [symmetric n (lo f) (hi g)]
    omega

theorem square (x : Int) : 0 ≤ x*x := by
  by_cases h : 0≤x
  · exact Int.mul_nonneg h h
  have g : 0 ≤ -x := by omega
  simpa [Int.neg_mul,Int.mul_neg] using Int.mul_nonneg g g

theorem nonnegative (n) (f : Vec) : 0 ≤ inner n f f := by
  induction n generalizing f with
  | zero => exact square _
  | succ n ih => exact Int.add_nonneg (ih _) (ih _)

theorem energy (n) (x f : Vec) :
    inner n (wedge n x f) (wedge n x f) +
      inner n (contract n x f) (contract n x f) = dot n x x * inner n f f := by
  rw [adjoint,← adjoint n x (contract n x f) f,← innerPlus,mixed,innerScale]

theorem normBase (n) : inner n (base n) (base n) = 1 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [base,inner,low,high,ih,innerZero];rfl

theorem component (n) (f : Vec) (i : Nat) :
    f i * f i ≤ inner n f f ∨ 2^n ≤ i := by
  induction n generalizing i f with
  | zero =>
    by_cases e : i=0
    · subst i;left;exact Int.le_refl _
    right;simp;omega
  | succ n ih =>
    rw [inner,Nat.pow_succ]
    rcases (show i=2*(i/2) ∨ i=2*(i/2)+1 by omega) with e|e
    · have u : f i = lo f (i/2) := congrArg f e
      rw [u]
      have := ih (lo f) (i/2)
      have := nonnegative n (hi f)
      omega
    have u : f i = hi f (i/2) := congrArg f e
    rw [u]
    have := ih (hi f) (i/2)
    have := nonnegative n (lo f)
    omega

def product (n : Nat) : List Vec → Int
  | [] => 1
  | x::xs => dot n x x * product n xs

theorem positiveDot (n) (x : Vec) : 0 ≤ dot n x x := by
  induction n generalizing x with
  | zero => exact Int.le_refl _
  | succ n ih => exact Int.add_nonneg (square _) (ih _)

theorem estimate (n) (rs : List Vec) :
    inner n (blade n rs) (blade n rs) ≤ product n rs := by
  induction rs with
  | nil => exact Int.le_of_eq (normBase n)
  | cons x xs ih =>
    rw [blade,product]
    have := energy n x (blade n xs)
    have := nonnegative n (contract n x (blade n xs))
    have := Int.mul_le_mul_of_nonneg_left ih (positiveDot n x)
    omega

theorem hadamard (n) (rs : List Vec) : det n rs * det n rs ≤ product n rs := by
  have t := component n (blade n rs) (2^n-1)
  have p : 0<2^n := Nat.pow_pos (by decide)
  exact Int.le_trans (t.resolve_right (by omega)) (estimate n rs)

#print axioms energy
#print axioms hadamard

end Exterior
