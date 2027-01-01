import ExteriorCofactor
namespace Exterior
variable {n d m i j k : Nat}

variable {rs us vs : List Vec} {x y : Vec}

theorem dotSymm (n) (x y : Vec) : dot n x y = dot n y x := by
  induction n generalizing x y with
  | zero => rfl
  | succ n ih => rw [dot,dot,ih (tail x),Int.mul_comm (x 0)]

theorem dotPlus (n) (x y z : Vec) : dot n (plus x y) z = dot n x z + dot n y z := by
  induction n generalizing x y z with
  | zero => rfl
  | succ n ih => simp only [dot,tailPlus,ih,plus];grind

theorem dotScale (n) (a) (x y : Vec) : dot n (scale a x) y = a*dot n x y := by
  induction n generalizing x y with
  | zero => simp [dot]
  | succ n ih => simp only [dot,tailScale,ih,scale];grind

theorem duplicate (h : x ∈ rs) (n) : blade n (x::rs) = zero := by
  induction rs with
  | nil => contradiction
  | cons y rs ih =>
    rcases List.mem_cons.mp h with rfl|m
    · exact repeated ..
    rw [blade,blade,swap,← blade,ih m,wedgeZero]
    funext i;simp [neg,zero]

theorem normal (n) (rs : List Vec) : Perp n (cross n rs) rs := by
  intro x m
  rw [dotSymm,← cofactor,det,duplicate m]
  rfl

theorem switch (n) (x y : Vec) (rs : List Vec) :
    det n (x::y::rs) = -det n (y::x::rs) := by
  rw [det,blade,blade,swap]
  rfl

theorem move (n) (x : Vec) (us vs : List Vec) :
    blade n (us++x::vs) = scale ((-1 : Int)^us.length) (blade n (x::(us++vs))) := by
  induction us with
  | nil => funext i;simp [scale]
  | cons y us ih =>
    simp only [List.cons_append,blade,ih,List.length_cons,wedgeScale]
    rw [swap n x y,Int.pow_succ]
    funext i;simp [scale,neg,Int.neg_mul,Int.mul_neg]

theorem front (n) (x : Vec) (us vs : List Vec) :
    det n (us++x::vs) ≠ 0 ↔ det n (x::(us++vs)) ≠ 0 := by
  rw [det,det,move,scale]
  have p : (-1:Int)^us.length ≠ 0 := Int.pow_ne_zero (by decide)
  exact ⟨fun h z => h (by rw [z,Int.mul_zero]),fun h => Int.mul_ne_zero p h⟩

def basis : Nat → List Vec
  | 0 => []
  | n+1 => unit 0 :: (basis n).map shift

theorem basisLength (n) : (basis n).length=n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [basis,ih]

theorem skip (n) (rs : List Vec) : lo (blade (n+1) (rs.map shift)) = blade n rs := by
  induction rs with
  | nil => rw [List.map_nil,blade,base,low,blade]
  | cons x rs ih => rw [List.map_cons,blade,wedge,low,ih,tailShift,blade]

theorem wedgeZeroLeft (n) (f : Vec) : wedge n zero f = zero := by
  have h : scale 0 f = zero := by funext i;simp [scale,zero]
  rw [← h,wedgeLinear]
  funext i;simp [scale]

theorem identity (n : Nat) : det n (basis n) = 1 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have p : 0<2^n := Nat.pow_pos (by decide)
    have z : tail (unit 0)=zero := by funext i;simp [tail,unit,zero]
    have e : hi (blade (n+1) (basis (n+1))) = blade n (basis n) := by
      rw [basis,blade,wedge,high,skip,z,wedgeZeroLeft]
      funext i;simp [plus,neg,scale,unit,zero]
    rw [det,show 2^(n+1)-1=2*(2^n-1)+1 by rw [Nat.pow_succ];omega]
    exact (congrFun e _).trans ih

#print axioms normal
#print axioms identity

end Exterior
