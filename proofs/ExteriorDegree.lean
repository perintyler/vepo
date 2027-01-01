import ExteriorEnergy
namespace Exterior
variable {n d m i j k : Nat}

def degree : Nat → Nat → Nat
  | 0,_ => 0
  | n+1,i => degree n (i/2)+i%2

theorem below (n i : Nat) : degree n i ≤ n := by
  induction n generalizing i with
  | zero => exact Nat.le_refl _
  | succ n ih => rw [degree];have := ih (i/2);omega

theorem increase (f x : Vec) (a : ∀ i, degree n i < k → f i=0)
    (i) (l : degree n i < k+1) : wedge n x f i = 0 := by
  induction n generalizing x f k i with
  | zero => rfl
  | succ n ih =>
    rw [degree] at l
    rw [wedge,join]
    split
    · apply ih _ _ (k:=k) _ _ (by omega)
      intro j h
      apply a
      rw [degree,show 2*j/2=j by omega,show 2*j%2=0 by omega]
      omega
    have g : lo f (i/2) = 0 := by
      apply a
      rw [degree,show 2*(i/2)/2=i/2 by omega,show 2*(i/2)%2=0 by omega]
      omega
    have p : wedge n (tail x) (hi f) (i/2) = 0 := by
      apply ih _ _ (k:=k-1) _ _ (by omega)
      intro j h
      apply a
      rw [degree,show (2*j+1)/2=j by omega,show (2*j+1)%2=1 by omega]
      omega
    simp [plus,neg,scale,p,g]

theorem grade (n) (rs : List Vec) (i : Nat) (h : degree n i < rs.length) :
    blade n rs i = 0 := by
  induction rs generalizing i with
  | nil => contradiction
  | cons x xs ih => exact increase _ _ ih _ h

theorem excess (rs : List Vec) (h : n < rs.length) : blade n rs = zero := by
  funext i
  exact grade _ _ _ (Nat.lt_of_le_of_lt (below ..) h)

def Perp (n : Nat) (x : Vec) (rs : List Vec) := ∀ y ∈ rs, dot n x y = 0

theorem annihilate {x : Vec} {rs : List Vec} (h : Perp n x rs) :
    contract n x (blade n rs) = zero := by
  induction rs with
  | nil => exact vacuum n x
  | cons y rs ih =>
    have e := mixed n x y (blade n rs)
    rw [ih (fun _ t => h _ (List.mem_cons_of_mem _ t)),wedgeZero,h _ (by simp)] at e
    funext i
    have := congrFun e i
    simpa [plus,scale,zero,blade] using this

theorem cramer (x y z : Vec) (rs : List Vec) (l : rs.length+1=n)
    (h : Perp n x rs) :
    dot n x y * det n (z::rs) = dot n x z * det n (y::rs) := by
  have t := mixed n x y (wedge n z (blade n rs))
  have b := excess (n:=n) (y::z::rs) (by simp;omega)
  rw [blade,blade] at b
  have g := mixed n x z (blade n rs)
  rw [annihilate h,wedgeZero] at g
  have f : contract n x (wedge n z (blade n rs)) = scale (dot n x z) (blade n rs) := by
    funext i;simpa [plus,zero] using congrFun g i
  rw [b,contractZero,f,wedgeScale] at t
  simpa [plus,zero,scale,det,blade] using (congrFun t (2^n-1)).symm

#print axioms excess
#print axioms cramer

end Exterior
