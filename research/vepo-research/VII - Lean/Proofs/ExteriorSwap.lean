import ExteriorLinear
namespace Exterior
variable {n d m i j k : Nat}

theorem wedgePlus (n) (x y f : Vec) :
    wedge n (plus x y) f = plus (wedge n x f) (wedge n y f) := by
  induction n generalizing x y f with
  | zero => funext i;simp [wedge,plus,zero]
  | succ n ih =>
    apply both <;> simp only [wedge,loPlus,hiPlus,low,high,tailPlus,ih] <;>
      funext i <;> simp only [plus,scale,neg] <;> grind

theorem wedgeLinear (n) (a : Int) (x f : Vec) :
    wedge n (scale a x) f = scale a (wedge n x f) := by
  induction n generalizing x f with
  | zero => funext i;simp [wedge,scale,zero]
  | succ n ih =>
    apply both <;> simp only [wedge,loScale,hiScale,low,high,tailScale,ih] <;>
      funext i <;> simp only [plus,scale,neg] <;> grind

theorem wedgeNegLeft (n) (x f : Vec) : wedge n (neg x) f = neg (wedge n x f) := by
  have e (v : Vec) : neg v = scale (-1) v := by funext i;simp [scale,neg]
  rw [e,wedgeLinear,← e]

theorem swap (n) (x y f : Vec) :
    wedge n x (wedge n y f) = neg (wedge n y (wedge n x f)) := by
  induction n generalizing x y f with
  | zero => funext i;simp [wedge,neg,zero]
  | succ n ih =>
    apply both
    · simp only [wedge,loNeg,low]
      exact ih _ _ _
    simp only [wedge,hiNeg,low,high,wedgeRight,wedgeScale,wedgeNeg]
    rw [ih (tail x) (tail y) (hi f)]
    funext i
    simp only [plus,neg,scale]
    omega

theorem repeated (n) (x f : Vec) : wedge n x (wedge n x f) = zero := by
  funext i
  have e := congrFun (swap n x x f) i
  unfold neg at e
  unfold zero;omega

theorem mixed (n) (x y f : Vec) :
    plus (contract n x (wedge n y f)) (wedge n y (contract n x f)) =
      scale (dot n x y) f := by
  induction n generalizing x y f with
  | zero => funext i;simp [contract,wedge,plus,zero,dot,scale]
  | succ n ih =>
    apply both
    · simp only [wedge,contract,dot,loPlus,loScale,low,high,wedgeRight,wedgeScale]
      funext i
      have e := congrFun (ih (tail x) (tail y) (lo f)) i
      simp only [plus,scale,neg] at *
      grind
    simp only [wedge,contract,dot,hiPlus,hiScale,low,high,
      contractRight,contractScale,contractNeg,wedgeNeg]
    funext i
    have e := congrFun (ih (tail x) (tail y) (hi f)) i
    simp only [plus,scale,neg] at *
    grind

theorem vacuum (n) (x : Vec) : contract n x (base n) = zero := by
  induction n generalizing x with
  | zero => rfl
  | succ n ih =>
    apply both <;> simp only [contract,base,loZero,hiZero,low,high,ih,contractZero] <;>
      funext i <;> simp [plus,scale,neg,zero]

#print axioms swap
#print axioms mixed

end Exterior
