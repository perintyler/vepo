import ExteriorDegree
namespace Exterior
variable {n d m i j k : Nat}

def unit (i : Nat) : Vec := fun j => if j=i then 1 else 0
def shift (x : Vec) : Vec := fun j => if j=0 then 0 else x (j-1)

theorem tailShift (x : Vec) : tail (shift x) = x := by funext i;simp [tail,shift]
theorem shiftUnit (i) : shift (unit i) = unit (i+1) := by
  funext j
  cases j <;> simp [unit,shift]

theorem split (x : Vec) : x=plus (scale (x 0) (unit 0)) (shift (tail x)) := by
  funext j
  cases j <;> simp [plus,scale,unit,tail,shift]

theorem dotZero (n) (x : Vec) : dot n x zero = 0 := by
  induction n generalizing x with
  | zero => rfl
  | succ n ih => rw [dot,tailZero,ih];simp [zero]

theorem eval (x : Vec) (l : i<n) : dot n x (unit i) = x i := by
  induction n generalizing i x with
  | zero => omega
  | succ n ih =>
    cases i with
    | zero =>
      have e : tail (unit 0) = zero := by funext j;simp [tail,unit,zero]
      rw [dot,e,dotZero];simp [unit]
    | succ i =>
      rw [dot,← shiftUnit,tailShift,ih _ (by omega)]
      simp [shift,tail]

def Linear (L : Vec → Int) (n : Nat) :=
  (∀ x y, L (plus x y) = L x + L y) ∧
  (∀ a x, L (scale a x) = a * L x) ∧
  ∀ x y, (∀ i, i<n → x i=y i) → L x=L y

theorem represent {L : Vec → Int} (h : Linear L n) (x : Vec) :
    L x = dot n x (fun i => L (unit i)) := by
  induction n generalizing L x with
  | zero =>
    rw [dot,← h.2.2 (scale 0 x) x (by intros;omega),h.2.1,Int.zero_mul]
  | succ n ih =>
    let M := fun y => L (shift y)
    have a : Linear M n := by
      refine ⟨?_,?_,?_⟩
      · intro y z
        have e : shift (plus y z) = plus (shift y) (shift z) := by
          funext i;cases i <;> simp [shift,plus]
        unfold M;rw [e,h.1]
      · intro a y
        have e : shift (scale a y) = scale a (shift y) := by
          funext i;cases i <;> simp [shift,scale]
        unfold M;rw [e,h.2.1]
      intro y z f
      apply h.2.2
      intro i l
      cases i with
      | zero => rfl
      | succ i => simp [shift,f i (by omega)]
    have e : (fun i => M (unit i)) = tail (fun i => L (unit i)) := by
      funext i;simp [tail,M,shiftUnit]
    have t := ih a (tail x)
    rw [e] at t
    exact (congrArg L (split x)).trans (by rw [h.1,h.2.1,dot,← t])

theorem wedgeEq {x y : Vec} (e : ∀ i, i<n → x i = y i) (f : Vec) :
    wedge n x f = wedge n y f := by
  induction n generalizing x y f with
  | zero => rfl
  | succ n ih =>
    have g : ∀ i, i<n → tail x i = tail y i := fun i l => e (i+1) (by omega)
    rw [wedge,wedge,e 0 (by omega),ih g,ih g]

def cross (n : Nat) (rs : List Vec) : Vec := fun i => det n (unit i :: rs)

theorem cofactor (n) (x : Vec) (rs : List Vec) :
    det n (x::rs) = dot n x (cross n rs) := by
  apply represent (L:=fun y => det n (y::rs))
  refine ⟨?_,?_,?_⟩
  · intro a b
    simp only [det,blade];rw [wedgePlus];rfl
  · intro a b
    simp only [det,blade];rw [wedgeLinear];rfl
  intro a b h
  simp only [det,blade];rw [wedgeEq h]

#print axioms cofactor

end Exterior
