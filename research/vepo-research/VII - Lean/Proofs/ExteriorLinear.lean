import ExteriorDefs
namespace Exterior
variable {n d m i j k : Nat}

theorem loPlus (u v : Vec) : lo (plus u v) = plus (lo u) (lo v) := rfl
theorem loScale (a : Int) (v : Vec) : lo (scale a v) = scale a (lo v) := rfl
theorem loNeg (v : Vec) : lo (neg v) = neg (lo v) := rfl
theorem loZero : lo zero = zero := rfl
theorem hiPlus (u v : Vec) : hi (plus u v) = plus (hi u) (hi v) := rfl
theorem hiScale (a : Int) (v : Vec) : hi (scale a v) = scale a (hi v) := rfl
theorem hiNeg (v : Vec) : hi (neg v) = neg (hi v) := rfl
theorem hiZero : hi zero = zero := rfl
theorem tailPlus (u v : Vec) : tail (plus u v) = plus (tail u) (tail v) := rfl
theorem tailScale (a : Int) (v : Vec) : tail (scale a v) = scale a (tail v) := rfl
theorem tailNeg (v : Vec) : tail (neg v) = neg (tail v) := rfl
theorem tailZero : tail zero = zero := rfl

theorem wedgeRight (n) (x : Vec) (f g : Vec) : wedge n x (plus f g) = plus (wedge n x f) (wedge n x g) := by
  induction n generalizing x f g with
  | zero => funext i;simp [wedge,plus,zero]
  | succ n ih =>
    apply both <;> simp only [wedge,loPlus,hiPlus,low,high,ih] <;>
      funext i <;> simp only [plus,scale,neg] <;> grind

theorem wedgeScale (n) (x : Vec) (a : Int) (f : Vec) : wedge n x (scale a f) = scale a (wedge n x f) := by
  induction n generalizing x f with
  | zero => funext i;simp [wedge,scale,zero]
  | succ n ih =>
    apply both <;> simp only [wedge,loScale,hiScale,low,high,ih] <;>
      funext i <;> simp only [plus,scale,neg] <;> grind

theorem wedgeNeg (n) (x : Vec) (f : Vec) : wedge n x (neg f) = neg (wedge n x f) := by
  induction n generalizing x f with
  | zero => funext i;simp [wedge,neg,zero]
  | succ n ih =>
    apply both <;> simp only [wedge,loNeg,hiNeg,low,high,ih] <;>
      funext i <;> simp only [plus,scale,neg] <;> grind

theorem wedgeZero (n) (x : Vec) : wedge n x zero = zero := by
  induction n generalizing x with
  | zero => funext i;simp [wedge,zero]
  | succ n ih =>
    apply both <;> simp only [wedge,loZero,hiZero,low,high,ih] <;>
      funext i <;> simp only [plus,scale,neg,zero] <;> grind

theorem contractRight (n) (x : Vec) (f g : Vec) : contract n x (plus f g) = plus (contract n x f) (contract n x g) := by
  induction n generalizing x f g with
  | zero => funext i;simp [contract,plus,zero]
  | succ n ih =>
    apply both <;> simp only [contract,loPlus,hiPlus,low,high,ih] <;>
      funext i <;> simp only [plus,scale,neg] <;> grind

theorem contractScale (n) (x : Vec) (a : Int) (f : Vec) : contract n x (scale a f) = scale a (contract n x f) := by
  induction n generalizing x f with
  | zero => funext i;simp [contract,scale,zero]
  | succ n ih =>
    apply both <;> simp only [contract,loScale,hiScale,low,high,ih] <;>
      funext i <;> simp only [plus,scale,neg] <;> grind

theorem contractNeg (n) (x : Vec) (f : Vec) : contract n x (neg f) = neg (contract n x f) := by
  induction n generalizing x f with
  | zero => funext i;simp [contract,neg,zero]
  | succ n ih =>
    apply both <;> simp only [contract,loNeg,hiNeg,low,high,ih] <;>
      funext i <;> simp only [plus,scale,neg] <;> grind

theorem contractZero (n) (x : Vec) : contract n x zero = zero := by
  induction n generalizing x with
  | zero => funext i;simp [contract,zero]
  | succ n ih =>
    apply both <;> simp only [contract,loZero,hiZero,low,high,ih] <;>
      funext i <;> simp only [plus,scale,neg,zero] <;> grind

#print axioms wedgeRight

end Exterior
